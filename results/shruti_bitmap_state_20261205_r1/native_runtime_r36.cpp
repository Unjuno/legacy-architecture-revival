#include <openssl/evp.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <memory>
#include <mutex>
#include <numeric>
#include <sys/resource.h>
#include <sched.h>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <tuple>
#include <unordered_set>
#include <utility>
#include <vector>

using Clock = std::chrono::steady_clock;
using U64 = std::uint64_t;
using Fact = std::pair<int, int>;

struct KB {
    int seed = 0, size = 0, depth = 0, predicates = 256, entities = 256;
    std::string stratum;
    std::vector<Fact> rules;
    std::vector<Fact> initial;
    std::vector<Fact> queries;
};

static double seconds(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double>(b - a).count();
}

static U64 key(int p, int e) {
    return (static_cast<U64>(static_cast<std::uint32_t>(p)) << 32) |
           static_cast<std::uint32_t>(e);
}

static int pred(U64 k) { return static_cast<int>(k >> 32); }
static int entity(U64 k) { return static_cast<int>(k & 0xffffffffULL); }

static std::string sha256_items(std::vector<U64> ordered) {
    std::sort(ordered.begin(), ordered.end());
    std::string canonical;
    canonical.reserve(ordered.size() * 16);
    for (U64 x : ordered) {
        canonical += std::to_string(pred(x));
        canonical.push_back(',');
        canonical += std::to_string(entity(x));
        canonical.push_back('\n');
    }
    unsigned char digest[EVP_MAX_MD_SIZE];
    unsigned int digest_len = 0;
    EVP_MD_CTX* ctx = EVP_MD_CTX_new();
    if (!ctx) throw std::runtime_error("EVP_MD_CTX_new failed");
    bool ok = EVP_DigestInit_ex(ctx, EVP_sha256(), nullptr) == 1 &&
              EVP_DigestUpdate(ctx, canonical.data(), canonical.size()) == 1 &&
              EVP_DigestFinal_ex(ctx, digest, &digest_len) == 1;
    EVP_MD_CTX_free(ctx);
    if (!ok || digest_len != 32) throw std::runtime_error("SHA-256 failed");
    std::ostringstream out;
    out << std::hex << std::setfill('0');
    for (unsigned int i = 0; i < digest_len; ++i) out << std::setw(2) << static_cast<int>(digest[i]);
    return out.str();
}

static std::string sha256_facts(const std::unordered_set<U64>& facts) {
    return sha256_items(std::vector<U64>(facts.begin(), facts.end()));
}

static KB read_kb(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open input: " + path);
    KB kb;
    std::string line;
    bool have_meta = false;
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        std::istringstream row(line);
        char kind;
        row >> kind;
        if (kind == 'M') {
            std::string meta;
            row >> meta >> kb.seed >> kb.size >> kb.depth >> kb.stratum;
            if (meta != "ETA") throw std::runtime_error("bad META record");
            have_meta = true;
        } else if (kind == 'R' || kind == 'F' || kind == 'Q') {
            int a, b;
            if (!(row >> a >> b)) throw std::runtime_error("malformed pair record");
            if (kind == 'R') kb.rules.emplace_back(a, b);
            else if (kind == 'F') kb.initial.emplace_back(a, b);
            else kb.queries.emplace_back(a, b);
        } else {
            throw std::runtime_error("unknown record kind");
        }
    }
    if (!have_meta || kb.rules.empty() || kb.initial.empty() || kb.queries.size() != 512)
        throw std::runtime_error("input record counts disagree with META");
    return kb;
}

static bool set_affinity(const std::string& csv) {
    cpu_set_t set;
    CPU_ZERO(&set);
    std::istringstream in(csv);
    std::string token;
    bool any = false;
    while (std::getline(in, token, ',')) {
        if (token.empty()) continue;
        int cpu = std::stoi(token);
        if (cpu < 0 || cpu >= CPU_SETSIZE) throw std::runtime_error("CPU id out of range");
        CPU_SET(cpu, &set);
        any = true;
    }
    return !any || sched_setaffinity(0, sizeof(set), &set) == 0;
}

static std::string json_array(const std::vector<int>& values) {
    std::ostringstream out;
    out << '[';
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i) out << ',';
        out << values[i];
    }
    out << ']';
    return out.str();
}

struct Result {
    std::vector<int> answers;
    std::vector<double> repeated;
    std::size_t closure_count = 0;
    std::string closure_hash;
    std::vector<std::string> owner_hashes;
    long long rule_checks = 0, derived = 0, messages = 0, initial_messages = 0;
    long long route_rows = 0, accepted = 0;
    double build_s = 0, inference_s = 0, query_s = 0;
};

static Result sequential(const KB& kb, double load_s) {
    Result r;
    auto build0 = Clock::now();
    std::vector<std::vector<int>> outgoing(kb.predicates);
    for (auto [p, q] : kb.rules) outgoing[p].push_back(q);
    r.build_s = seconds(build0, Clock::now());
    auto infer0 = Clock::now();
    std::unordered_set<U64> known;
    known.reserve(kb.initial.size() * 4 + 1024);
    std::deque<U64> agenda;
    for (auto [p, e] : kb.initial) {
        U64 item = key(p, e);
        if (known.insert(item).second) agenda.push_back(item);
    }
    while (!agenda.empty()) {
        U64 item = agenda.front(); agenda.pop_front();
        for (int q : outgoing[pred(item)]) {
            ++r.rule_checks;
            U64 derived = key(q, entity(item));
            if (known.insert(derived).second) {
                agenda.push_back(derived);
                ++r.derived;
            }
        }
    }
    r.inference_s = seconds(infer0, Clock::now());
    r.closure_count = known.size();
    r.closure_hash = sha256_facts(known);
    auto query0 = Clock::now();
    r.answers.reserve(kb.queries.size());
    for (auto [p, e] : kb.queries) r.answers.push_back(known.count(key(p, e)) ? 1 : 0);
    r.query_s = seconds(query0, Clock::now());
    for (int n = 0; n < 5; ++n) {
        auto t0 = Clock::now();
        std::vector<int> check;
        check.reserve(kb.queries.size());
        for (auto [p, e] : kb.queries) check.push_back(known.count(key(p, e)) ? 1 : 0);
        r.repeated.push_back(seconds(t0, Clock::now()));
        if (check != r.answers) throw std::runtime_error("sequential repeated-query mismatch");
    }
    r.accepted = static_cast<long long>(known.size());
    (void)load_s;
    return r;
}

struct SplitMix64 {
    U64 state;
    explicit SplitMix64(U64 s) : state(s) {}
    U64 next() {
        U64 z = (state += 0x9E3779B97F4A7C15ULL);
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        return z ^ (z >> 31);
    }
};

struct Message {
    int type = 0; // 0 = activation, 1 = query
    int p = 0, e = 0;
    std::vector<std::tuple<int, int, int>> query_rows;
};

struct WorkerQueue {
    std::mutex mutex;
    std::condition_variable cv;
    std::deque<Message> messages;
};

struct WorkerOutput {
    std::unordered_set<U64> facts;
    std::vector<std::pair<int, int>> answers;
    std::vector<double> repeated;
    std::string hash;
    std::size_t closure_count = 0;
    long long accepted = 0, rule_checks = 0, derived = 0, sent = 0;
};

static Result asynchronous(const KB& kb, int workers, bool bitmap) {
    Result r;
    auto build0 = Clock::now();
    U64 seed_state = static_cast<U64>(kb.seed) ^ (static_cast<U64>(workers) << 32) ^
                     (static_cast<U64>(kb.size) << 8) ^ static_cast<U64>(kb.depth);
    SplitMix64 rng(seed_state);
    std::vector<int> owners(kb.predicates);
    for (int p = 0; p < kb.predicates; ++p) owners[p] = static_cast<int>(rng.next() % static_cast<U64>(workers));
    std::vector<std::vector<std::vector<int>>> by_antecedent(
        workers, std::vector<std::vector<int>>(kb.predicates));
    std::vector<std::vector<int>> routes(kb.predicates);
    for (int p = 0; p < kb.predicates; ++p) routes[p].push_back(owners[p]);
    for (auto [p, q] : kb.rules) {
        by_antecedent[owners[q]][p].push_back(q);
        routes[p].push_back(owners[q]);
    }
    for (auto& row : routes) {
        std::sort(row.begin(), row.end());
        row.erase(std::unique(row.begin(), row.end()), row.end());
        r.route_rows += static_cast<long long>(row.size());
    }
    r.build_s = seconds(build0, Clock::now());
    auto queues = std::make_unique<WorkerQueue[]>(workers);
    std::vector<WorkerOutput> output(workers);
    std::atomic<long long> pending(0);
    std::mutex done_mutex;
    std::condition_variable done_cv;
    std::vector<std::thread> threads;
    threads.reserve(workers);
    std::vector<std::vector<std::tuple<int, int, int>>> owner_queries(workers);
    for (std::size_t i = 0; i < kb.queries.size(); ++i) {
        auto [p, e] = kb.queries[i];
        owner_queries[owners[p]].emplace_back(static_cast<int>(i), p, e);
    }
    auto infer0 = Clock::now();
    for (int wid = 0; wid < workers; ++wid) {
        threads.emplace_back([&, wid]() {
            std::vector<std::unordered_set<U64>> seen_hash(bitmap ? 0 : kb.predicates);
            std::vector<U64> seen_bitmap(bitmap ? (kb.predicates * kb.entities + 63) / 64 : 0, 0);
            WorkerOutput& result = output[wid];
            auto contains = [&](int p, int e) {
                if (!bitmap) return seen_hash[p].count(key(p, e)) != 0;
                std::size_t bit = static_cast<std::size_t>(p) * kb.entities + e;
                return (seen_bitmap[bit >> 6] & (1ULL << (bit & 63))) != 0;
            };
            auto accept = [&](int p, int e) {
                if (!bitmap) return seen_hash[p].insert(key(p, e)).second;
                std::size_t bit = static_cast<std::size_t>(p) * kb.entities + e;
                U64 mask = 1ULL << (bit & 63);
                bool fresh = (seen_bitmap[bit >> 6] & mask) == 0;
                seen_bitmap[bit >> 6] |= mask;
                return fresh;
            };
            while (true) {
                Message msg;
                {
                    std::unique_lock<std::mutex> lock(queues[wid].mutex);
                    queues[wid].cv.wait(lock, [&]() { return !queues[wid].messages.empty(); });
                    msg = std::move(queues[wid].messages.front());
                    queues[wid].messages.pop_front();
                }
                if (msg.type == 1) {
                    result.answers.reserve(msg.query_rows.size());
                    for (auto [idx, p, e] : msg.query_rows)
                        result.answers.emplace_back(idx, contains(p, e) ? 1 : 0);
                    for (int n = 0; n < 5; ++n) {
                        auto q0 = Clock::now();
                        std::vector<int> check;
                        check.reserve(msg.query_rows.size());
                        for (auto [idx, p, e] : msg.query_rows)
                            check.push_back(contains(p, e) ? 1 : 0);
                        result.repeated.push_back(seconds(q0, Clock::now()));
                        std::vector<int> expected;
                        for (auto [idx, answer] : result.answers) expected.push_back(answer);
                        if (check != expected) throw std::runtime_error("async repeated-query mismatch");
                    }
                    if (bitmap) {
                        std::vector<U64> owner_facts;
                        for (int p = 0; p < kb.predicates; ++p) if (owners[p] == wid)
                            for (int e = 0; e < kb.entities; ++e) if (contains(p, e))
                                owner_facts.push_back(key(p, e));
                        result.closure_count = owner_facts.size();
                        result.hash = sha256_items(std::move(owner_facts));
                    } else {
                        result.closure_count = result.facts.size();
                        result.hash = sha256_facts(result.facts);
                    }
                    break;
                }
                bool inserted = accept(msg.p, msg.e);
                if (inserted) {
                    ++result.accepted;
                    if (!bitmap && owners[msg.p] == wid) result.facts.insert(key(msg.p, msg.e));
                    for (int q : by_antecedent[wid][msg.p]) {
                        ++result.rule_checks;
                        ++result.derived;
                        for (int dest : routes[q]) {
                            pending.fetch_add(1, std::memory_order_relaxed);
                            Message next; next.type = 0; next.p = q; next.e = msg.e;
                            {
                                std::lock_guard<std::mutex> lock(queues[dest].mutex);
                                queues[dest].messages.push_back(std::move(next));
                            }
                            queues[dest].cv.notify_one();
                            ++result.sent;
                        }
                    }
                }
                long long old = pending.fetch_sub(1, std::memory_order_acq_rel);
                if (old == 1) {
                    std::lock_guard<std::mutex> lock(done_mutex);
                    done_cv.notify_one();
                }
            }
        });
    }
    for (auto [p, e] : kb.initial) {
        for (int dest : routes[p]) {
            pending.fetch_add(1, std::memory_order_relaxed);
            Message initial; initial.type = 0; initial.p = p; initial.e = e;
            {
                std::lock_guard<std::mutex> lock(queues[dest].mutex);
                queues[dest].messages.push_back(std::move(initial));
            }
            queues[dest].cv.notify_one();
            ++r.initial_messages;
        }
    }
    {
        std::unique_lock<std::mutex> lock(done_mutex);
        done_cv.wait(lock, [&]() { return pending.load(std::memory_order_acquire) == 0; });
    }
    r.inference_s = seconds(infer0, Clock::now());
    auto query0 = Clock::now();
    for (int wid = 0; wid < workers; ++wid) {
        Message query; query.type = 1; query.query_rows = std::move(owner_queries[wid]);
        {
            std::lock_guard<std::mutex> lock(queues[wid].mutex);
            queues[wid].messages.push_back(std::move(query));
        }
        queues[wid].cv.notify_one();
    }
    for (auto& thread : threads) thread.join();
    r.query_s = seconds(query0, Clock::now());
    r.answers.assign(kb.queries.size(), -1);
    for (const auto& worker : output) {
        for (auto [idx, answer] : worker.answers) r.answers[idx] = answer;
        r.closure_count += worker.closure_count;
        r.owner_hashes.push_back(worker.hash);
        r.repeated.resize(5, 0.0);
        for (int i = 0; i < 5; ++i) r.repeated[i] = std::max(r.repeated[i], worker.repeated[i]);
        r.accepted += worker.accepted;
        r.rule_checks += worker.rule_checks;
        r.derived += worker.derived;
        r.messages += worker.sent;
    }
    if (std::find(r.answers.begin(), r.answers.end(), -1) != r.answers.end())
        throw std::runtime_error("async query coverage failure");
    r.messages += r.initial_messages;
    r.closure_hash = "";
    return r;
}

static void emit(const KB& kb, const Result& r, const std::string& mode, int workers,
                 double load_s) {
    struct rusage usage{};
    if (getrusage(RUSAGE_SELF, &usage) != 0) throw std::runtime_error("getrusage failed");
    std::cout << "{\"method\":\"" << mode << "\",\"answers\":" << json_array(r.answers)
              << ",\"closure_count\":" << r.closure_count
              << ",\"process_max_rss_kib\":" << usage.ru_maxrss;
    if (mode == "sequential") std::cout << ",\"closure_sha256\":\"" << r.closure_hash << "\"";
    else {
        std::cout << ",\"owner_closure_sha256\":[";
        for (std::size_t i = 0; i < r.owner_hashes.size(); ++i) {
            if (i) std::cout << ',';
            std::cout << '\"' << r.owner_hashes[i] << '\"';
        }
        std::cout << ']';
    }
    std::cout << ",\"stages_seconds\":{\"load_parse\":" << std::setprecision(12) << load_s
              << ",\"build\":" << r.build_s << ",\"inference\":" << r.inference_s
              << ",\"query\":" << r.query_s << "},\"repeated_query_seconds\":[";
    for (std::size_t i = 0; i < r.repeated.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << r.repeated[i];
    }
    std::cout << "],\"operations\":{\"input_facts\":" << kb.initial.size()
              << ",\"unique_facts\":" << r.closure_count << ",\"rule_checks\":" << r.rule_checks
              << ",\"derived_activations\":" << r.derived << ",\"messages_sent\":" << r.messages
              << ",\"initial_messages\":" << r.initial_messages << ",\"route_rows\":" << r.route_rows
              << ",\"accepted_events\":" << r.accepted << "},\"worker_count\":" << workers << "}\n";
    std::cout.flush();
}

int main(int argc, char** argv) {
    try {
        if (argc != 5) throw std::runtime_error("usage: native_runtime MODE WORKER_COUNT INPUT_PATH CPU_LIST");
        std::string mode = argv[1];
        int workers = std::stoi(argv[2]);
        if (mode != "sequential" && mode != "asynchronous_hash" && mode != "asynchronous_bitmap") throw std::runtime_error("unknown method");
        if (mode == "sequential") workers = 1;
        bool async = mode != "sequential";
        bool bitmap = mode == "asynchronous_bitmap";
        if (async && workers != 2 && workers != 4) throw std::runtime_error("worker count must be 2 or 4");
        if (!set_affinity(argv[4])) throw std::runtime_error("sched_setaffinity failed");
        auto load0 = Clock::now();
        KB kb = read_kb(argv[3]);
        double load_s = seconds(load0, Clock::now());
        Result result = !async ? sequential(kb, load_s) : asynchronous(kb, workers, bitmap);
        emit(kb, result, mode, workers, load_s);
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "ERROR: " << ex.what() << '\n';
        return 2;
    }
}
