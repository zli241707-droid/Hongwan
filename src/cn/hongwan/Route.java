package cn.hongwan;

import java.util.*;
import static cn.hongwan.Book.*;

/** Reverse flood per destination. The map generator conservatively excludes furniture. */
final class Route {
    static final int SIZE=128;
    static final int[] DIR={1,-1,SIZE,-SIZE};
    static final boolean[] tiles=new boolean[SIZE*SIZE];
    static {
        for (String row:lines("floor.txt")) {
            String[] v=row.split(" ");
            tiles[at(Integer.parseInt(v[0]),Integer.parseInt(v[1]))]=true;
        }
    }
    static int at(int x,int z) { return x+64+(z+64)*SIZE; }
    static double x(int pos) { return pos%SIZE-63.5; }
    static double z(int pos) { return pos/SIZE-63.5; }
    final int[] via=new int[tiles.length];
    final int[] distance=new int[tiles.length];
    final int end;
    Route(Point q) {
        end=at(q.x(),q.z());
        var queue=new int[tiles.length];
        int i=0,n=0;
        via[end]=end;
        queue[n++]=end;
        while(i<n) {
            int cell=queue[i++];
            for (int d:DIR) {
                int j=cell+d;
                if(tiles[j] && via[j]==0) {
                    via[j]=cell;
                    distance[j]=distance[cell]+1;
                    queue[n++]=j;
                }
            }
        }
    }
    int closest(double px,double pz) {
        if (Math.abs(px)>60 || Math.abs(pz)>60) return 0;
        int here=at((int)Math.floor(px),(int)Math.floor(pz));
        if(via[here]!=0) return here;
        double min=1e6;
        int best=0;
        for(int i=-3;i<=3;i++)for(int k=-3;k<=3;k++) {
            int pos=here+i+k*SIZE;
            double err=Math.hypot(x(pos)-px,z(pos)-pz);
            if(via[pos]!=0 && err<min) {min=err;best=pos;}
        }
        return best;
    }
    int ahead(int pos,int n) { for(int i=0;i<n;i++) pos=via[pos];return pos; }
}
