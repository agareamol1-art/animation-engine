in vec2 st;
flat in vec4 attrs;
flat in vec3 world;
out vec4 color;
void main(){
    float r=dot(st,st);
    if(r>1.)discard;
    float a=attrs.y;
    vec3 c=vec3(1.18,1.21,1.23);
    if(attrs.z>=5.){
        // Signed distances in billboard space. Blend only the antialiased edge.
        float d;
        c=vec3(1.35,.28,.06);
        if(attrs.z==5.){
            d=pow(abs(st.x),.52)+pow(abs(st.y),.52)-.97;
            c=vec3(2.5,1.95,.91);
        }else if(attrs.z==6.){
            d=min(length(st-vec2(0.,-.57))-.157,
                  max(abs(st.x)-.144-.055*st.y,abs(st.y-.278)-.45));
        }else if(attrs.z==7.){
            d=st.y<-.24?length(st+vec2(0.,.24))-.42:
                         abs(st.x)-.42*pow(max(0.,(.70-st.y)/.94),.73)+max(0.,st.y-.70);
            c=length(st+vec2(.21,.24))<.094?vec3(1.):vec3(.17,.82,1.29);
        }else if(attrs.z==9.){
            c=vec3(.72,1.,1.34);
            d=2.;
            for(int i=-1;i<=1;i++){
                float size=.20+.045*float(i);
                vec2 p=(st-vec2(.46,.34)*float(i))/size;
                float bars=max(abs(p.x)-.84,abs(abs(p.y)-.87)-.14);
                float diagonal=max(abs(p.y)-.87,abs(p.x-.83*p.y)-.20);
                d=min(d,size*min(bars,diagonal));
            }
        }else{
            d=min(length(st+vec2(.50,.70))-.074,length(st+vec2(.30,.46))-.115);
            d=min(d,min(length(st-vec2(0.,.35))-.49,length(vec2(abs(st.x)-.42,st.y-.15))-.39));
            c=vec3(1.15);
        }
        float aa=max(fwidth(d),.005);
        if(attrs.z!=5.)c=mix(c,ink,smoothstep(-aa,aa,d));
        a*=1.-smoothstep(.053-aa,.053+aa,d);
    }else if(attrs.z==1.){
        vec2 p=st*.137+attrs.ww+vec2(.02,.11)*tm;
        float f=noise(p)*.65+noise(p*2.7)*.23+noise(p*5.7)*.12;
        float edge=r+.84*(f-.47);
        vec3 normal=basis*vec3(st,sqrt(1.-r));
        float sunlit=dot(normal,light)*.47+.139+.074*(world.y+.28*world.z)/max(.6,attrs.x)-.81*(f-.5);
        c=mix(vec3(.287,.325,.639),vec3(1.276,1.19,1.08),sat(sunlit+.073));
        c+=vec3(.993,.824,.652)*smoothstep(.19,.89,edge)*sat(.77+dot(normal,light));
        a*=1.-smoothstep(.006,1.,edge);
    }else if(attrs.z>=2.){
        a*=sq(1.-r);
        if(attrs.z>2.5)c=mix(vec3(.481,.554,.718),vec3(.963,.935,.957),sat(.42+st.y+.2*st.x));
    }
    else a*=1.-smoothstep(.45,1.,r);
    if(attrs.z==4.)c=mix(vec3(.18,.48,.023),vec3(.79,1.,.19),sat(.55+st.y));
    c*=mix(vec3(1.),vec3(.49,.647,.99),storm);
    if(attrs.z==3.)c+=vec3(.246,.102,.018)*dawn*sat(.62+st.y-st.x);
    c+=flash*vec3(2.23,1.24,.39)*exp(-length(world-burst)*.21);
    color=vec4(c,a);
}
