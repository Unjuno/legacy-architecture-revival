#pragma once
// Each low byte is a row of an eight-node adjacency matrix.
inline void close_rows(X& a){
    for(int i=0;i<8;i++){
        int row=a[i];
        for(int& x:a) x|=row & -((x>>i)&1);
    }
}
inline X transpose_rows(const X& a){
    X in{};
    for(int i=0;i<8;i++) for(int j=0;j<8;j++)
        in[j]|=((a[i]>>j)&1)<<i;
    return in;
}

// Input is already transitively closed. Add all paths crossing u -> v.
inline void insert_edge(X& a,int u,int v){
    int suffix=a[v]|(1<<v);
    for(int& row:a) row|=suffix & -((row>>u)&1);
    a[u]|=suffix;
}
