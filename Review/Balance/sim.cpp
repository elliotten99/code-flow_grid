#include <array>
#include <random>
#include <algorithm>
#include <tuple>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <initializer_list>
#include <cassert>
#include <utility>
using namespace std;
using U=uint16_t;
using B=array<unsigned char,15>;
struct shape{int n; array<int,4> p; U mask;};
struct move1{int n=0;int p[5];};
// One shared deck per run. Every batch contains two copies of each order.
struct Deck{
  mt19937 gen; array<int,12> a;int p=12;
  Deck(int s):gen(s){}
  int next(){
    if (p==12){
      for(int i=0;i<12;i++)a[i]=i%6;
      // independent uniformly drawn integer with rejection
      for(int i=11;i>=1;i--){ uint32_t k; do{k=gen();}while(k<(-(i+1u))%(i+1u)); swap(a[i],a[k%(i+1)]);}
      p=0;
    }
    return a[p++];
  }
};
vector<shape> patterns[6];
vector<move1> acts[5];
// Positions are channel indices 0..14. Rows and columns in loc are zero-based.
int loc(int r,int c){return r*5+((r==1)?4-c:c);}
void init(){
 // Fixed orientations. Sort each candidate by ascending channel positions,
 // then sort the list descending, so the first matching group wins.
 vector<vector<pair<int,int>>> ps = {
   {{0,0},{0,1},{0,2}},          // horizontal
   {{0,0},{1,0},{2,0}},          // vertical
   {{0,0},{1,0},{1,1}},          // elbow
   {{0,0},{1,1},{2,2}},          // diagonal
   {{0,0},{0,1},{1,0},{1,1}},    // square
   {{0,0},{0,1},{0,2},{1,1}}     // T
 };
 for(int k=0;k<6;k++){
   for(int r=0;r<3;r++)for(int c=0;c<5;c++){
    shape m={(int)ps[k].size(),{0},0};int n=0;
    for(auto [i,j]:ps[k]){
       if(r+i>=3 || c+j>=5)break;
       int l=loc(r+i,c+j);
       m.p[n++]=l; m.mask|=1<<l;
    }
    if(n==m.n){
      if(m.n==3)sort(m.p.begin(),m.p.begin()+3);else sort(m.p.begin(),m.p.end());
      patterns[k].push_back(m);
    }
   }
   sort(patterns[k].begin(),patterns[k].end(),[](const shape&a,const shape&b){return a.p>b.p;});
 }
 auto make=[](int k,initializer_list<int> v){move1 a{};for(int l:v)a.p[a.n++]=l;acts[k].push_back(a);if(a.n>2){reverse(a.p,a.p+a.n);acts[k].push_back(a);}};
 for(int r=0;r<3;r++)for(int c=0;c<5;c++){
   int a=loc(r,c),b=loc(r,c+1),d=loc(r+1,c+1),e=loc(r+1,c);
   if(c<4)make(0,{a,b});
   if(r<2)make(0,{a,e});
   if(c<4&&r<2){make(1,{a,d});make(1,{b,e});make(2,{a,b,d,e});}
 }
 for(int r=0;r<3;r++)make(3,{loc(r,0),loc(r,1),loc(r,2),loc(r,3),loc(r,4)});
 for(int c=0;c<5;c++)make(4,{loc(0,c),loc(1,c),loc(2,c)});
}
inline bool hit(const B& b,const shape& s){
  unsigned char c=b[s.p[0]];
  return c&&c==b[s.p[1]]&&c==b[s.p[2]]&&(s.n==3||c==b[s.p[3]]);
}
// Compact against E3. Only destination cells of moved, surviving beads
// qualify for the next wave. Existing holes form an upstream prefix.
inline U removeFlow(B& b,U erased){
 U shifted=0;int j=14;
 for(int i=14;i>=0;i--){
   if(!b[i] || ((erased>>i)&1))continue;
   if(i!=j)shifted|=1<<j;
   b[j--]=b[i];
 }
 while(j>=0)b[j--]=0;
 return shifted;
}
struct play{
 B b;int score=-1,waves=0,used=0,mask=0,side=0;bool diverted=false;
};
struct Game{
   B b;Deck d;mt19937 stones,cards; int h[3];int q[2][3];play best{};bool enable,first,one;
   int drawC(){uint32_t k;do k=cards();while(!k);return k%5;}
   int drawB(){return (stones()&3)+1;}
   Game(int seed,int mode):d(3*seed),stones(3*seed+1),cards(3*seed+2),enable(mode&1),first(mode&2),one(mode&6){
     for(auto& x:b)x=drawB();
     for(auto& r:q)for(auto &i:r)i=d.next();
     for(int& i:h)i=drawC();
   }
   // Diversion is declared when submitting, before any flow.
   // It changes the second and third order to the opposite queue.
   void submit(const B& v,int side,const shape& s,int mask,int used,bool divert){
       B cur=v;
       U shifted=removeFlow(cur,s.mask);
       int score=s.n,waves=1;
       while(waves<3){
          bool more=false;
          int k=divert?q[1-side][waves-1]:q[side][waves];
          for(const shape& p:patterns[k]){
            if((shifted&p.mask)&&hit(cur,p)){
               shifted=removeFlow(cur,p.mask);score+=p.n*(++waves);more=true;break;
            }
          }
          if(!more)break;
       }
       auto rank = [](int w, int points, int cost, bool diverted) {
         return make_tuple(w, points, -cost, !diverted);
       };
       if (rank(waves, score, used, divert) <=
           rank(best.waves, best.score, best.used, best.diverted)) return;
       best={cur,score,waves,used,mask,side,divert};
   }
   void candidate(const B&v,int mask,int used){
      for(int side=0;side<2;side++)for(const shape& p:patterns[q[side][0]])if(hit(v,p)){
         submit(v,side,p,mask,used,false);
         if(enable&&used<2)submit(v,side,p,mask,used,true);
      }
      // No submission yet. Use shape proximity solely to rank setup moves.
      if(best.waves==0){
        int score=0;
        for(int side=0;side<2;side++)for(const shape& p:patterns[q[side][0]]){
            int cnts[5]={};int top=0;
            for(int i=0;i<p.n;i++) top=max(top,++cnts[v[p.p[i]]]);
            score+=p.n-top==1?100:(p.n-top==2);
        }
        if(score>best.score||(score==best.score&&used<best.used))best={v,score,0,used,mask,0,false};
      }
   }
   void visit(const B& v,int mask,int used){
      candidate(v,mask,used); if(used==2||(one&&used))return;
      if(best.waves==3 && best.score==24 && best.used<=used)return;
      // Repeated cards produce equal immediate moves. Try the first slot
      // here; a matching second card can still be used in the next step.
      int seen=0;
      for(int i=0;i<(first?1:3);i++)if(!((mask>>i)&1)&&!((seen>>h[i])&1)){
         seen|=1<<h[i];
         for(const move1& m:acts[h[i]]){
           B w=v;
           for(int j=1;j<m.n;j++)w[m.p[j]]=v[m.p[j-1]];
           w[m.p[0]]=v[m.p[m.n-1]];
           if(w!=v)visit(w,mask|(1<<i),used+1);
         }
      }
   }
   play step(){
      best=play{};visit(b,0,0);b=best.b;
      int zeros=0;
      for(auto& x:b)if(!x){zeros++;x=drawB();}
      assert(zeros>=3*best.waves&&zeros<=4*best.waves);
      for(int i=0;i<best.waves;i++){
         int *r=q[best.side^(i>0&&best.diverted)];r[0]=r[1];r[1]=r[2];r[2]=d.next();
      }
      // No order delivered: drop one remaining card, preferring duplicates.
      if(!best.waves){
        best.score=0;
        int drop=-1;
        for(int i=0;i<3;i++)if(!(best.mask&(1<<i))){
          if(drop<0)drop=i;
          else if(h[drop]==h[i]){drop=i;break;}
          else if(i==2 && !best.used && h[1]==h[2])drop=2;
        }
        if(first&&!best.used)drop=0;
        assert(drop!=-1);best.mask|=1<<drop;
      }
      // Refill empty slots left to right. Retained cards do not move.
      for(int i=0;i<3;i++)if(best.mask&(1<<i))h[i]=drawC();
      return best;
   }
};
// The worked example and flow invariants run before the statistical sample.
void checkExamples(){
    const array<int,6> counts = {9,5,8,3,8,6};
    const array<int,5> options = {22,16,16,6,10};
    for(int k=0;k<6;++k) assert(int(patterns[k].size())==counts[k]);
    for(int k=0;k<5;++k) assert(int(acts[k].size())==options[k]);

    // Enumerate every nonempty removal mask with every valid prior prefix
    // of holes. Label by bead identity, not by color, to check the flow.
    for(int holes=0;holes<15;holes++){
        for(int mask=1<<holes;mask<(1<<15);mask+=1<<holes){
            B observed{},expected{};
            int dest=holes+__builtin_popcount(unsigned(mask));
            U changed=0;
            for(int src=holes;src<15;src++){
                observed[src]=src+1;
                if((mask>>src)&1) continue;
                if(src!=dest) changed|=1<<dest;
                expected[dest++]=src+1;
            }
            auto actual=removeFlow(observed,mask);
            assert(dest==15 && observed==expected && actual==changed);
        }
    }

    Game g(1,0);
    // 1 blue, 2 orange, 3 purple, 4 green, in channel order.
    g.b=B{3,2,1,3,2,1,1,4,3,1,1,3,2,3,2};
    g.q[0][0]=0;g.q[0][1]=1;g.q[0][2]=2;
    g.q[1][0]=1;g.q[1][1]=4;g.q[1][2]=5;
    swap(g.b[2],g.b[7]); // C1 and C2
    for(auto p:patterns[0])if(p.mask==224){
        assert(hit(g.b,p));g.submit(g.b,0,p,1,1,false);
    }
    assert(g.best.waves==3&&g.best.score==18);
    swap(g.b[2],g.b[7]);
    swap(g.b[0],g.b[1]); // A1 and B1 from the initial board
    g.best=play{};
    for(auto p:patterns[1])if(p.mask==(2+256+2048)){
        assert(hit(g.b,p));g.submit(g.b,1,p,1,1,false);
    }
    assert(g.best.waves==1&&g.best.score==3);
}

int main(){
    init();
    checkExamples();
    // mode = full hand (0), leftmost only (2), any one card (4), plus
    // one if diversion is allowed. Output one row per seed and strategy.
    puts("mode,seed,turns,diverted");
    for(int mode=0;mode<6;mode++){
        for(int seed=1;seed<=2000;seed++){
            Game game(seed,mode);
            char turns[65]={};
            int diverted=0;
            for(int t=0;t<64;t++){
                play p=game.step();
                assert(p.waves>=0 && p.waves<=3);
                assert(p.used+int(p.diverted)<=2);
                assert(!p.diverted || game.enable);
                assert(!game.one || p.used<=1);
                assert(all_of(game.b.begin(),game.b.end(),[](int n){return n>=1 && n<=4;}));
                turns[t]=char('0'+p.waves);
                if(t<8 && p.diverted)++diverted;
            }
            printf("%d,%d,%s,%d\n",mode,seed,turns,diverted);
        }
    }
    return 0;
}
