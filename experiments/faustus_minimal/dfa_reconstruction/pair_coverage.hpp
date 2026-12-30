#pragma once
#include <algorithm>
#include <cstdint>
#include <vector>

// Each group contains row indices with identical selected predictions.
struct PairCoverage {
    std::vector<int> mass;
    std::vector<std::vector<int>> groups;

    void initialize() {
        groups.clear();
        groups.emplace_back();
        for(int i=0;i<int(mass.size());++i) if(mass[i]) groups.back().push_back(i);
    }

    void score(const uint8_t* votes, long long* gains) const {
        for(const auto& group:groups) {
            if(group.size()<2) continue;
            int yes[512]={}, total=0;
            for(int i:group) {
                total+=mass[i];
                for(int q=0;q<511;++q) yes[q]+=mass[i]*votes[i*512+q];
            }
            for(int q=0;q<511;++q) gains[q]+=1LL*yes[q]*(total-yes[q]);
        }
    }

    void split(const uint8_t* votes,int q) {
        const auto n=groups.size();
        for(size_t j=0;j<n;++j) {
            auto& g=groups[j];
            auto mid=std::partition(g.begin(),g.end(),[&](int i){return votes[i*512+q]==0;});
            if(mid==g.begin() || mid==g.end()) continue;
            std::vector<int> right(mid,g.end());
            g.erase(mid,g.end());
            groups.push_back(std::move(right));
        }
    }
};
