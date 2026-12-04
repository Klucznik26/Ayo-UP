#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float grainStrength;
    float chaos;
    float curvature;
    float roughness;
    float anisotropy;
    float lightX;
    float lightY;
    float lightPower;
    vec2 panelSize;
    vec4 metalColor;
    float materialMode;
} ubuf;

float hash(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}
float noise2(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f*f*(3.0-2.0*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float fbm(vec2 p) {
    return 0.53*noise2(p)+0.27*noise2(p*2.03+17.0)
         +0.13*noise2(p*4.11+31.0)+0.07*noise2(p*8.17+53.0);
}
vec3 crystal(vec2 uv, vec2 size, vec3 base, vec3 l, vec3 n, float diamond) {
    // One elongated cut gemstone: a single table and continuous bevels.
    // Work in physical panel units so the narrow panel is not tiled.
    float unit = max(1.0,min(size.x,size.y));
    vec2 p = (uv-0.5)*size/unit;
    vec2 halfSize = size/(2.0*unit);
    vec2 dist = halfSize-abs(p);
    float bevel = mix(0.13,0.23,ubuf.curvature);
    float edgeDist = min(dist.x,dist.y);
    float face = smoothstep(0.0,bevel,edgeDist);
    float sx = sign(p.x), sy = sign(p.y);
    // Four polished bevels, joined continuously at the corners.
    float wx = 1.0-smoothstep(bevel-0.007,bevel+0.007,dist.x);
    float wy = 1.0-smoothstep(bevel-0.007,bevel+0.007,dist.y);
    vec3 fn = normalize(vec3(sx*wx*0.88,sy*wy*0.88,
                            1.0-0.44*max(wx,wy))
                        + vec3(n.x*0.12,0.0,0.0));
    vec3 view = vec3(0,0,1);
    float ior = mix(1.58,2.42,diamond);
    vec3 ray = refract(-view,fn,1.0/ior);
    vec2 offset = ray.xy*0.20;
    // Broad internal reflections through the same body, not independent chips.
    vec2 inside = uv+offset*unit/size;
    float broad = fbm(inside*vec2(2.4,4.0)+vec2(3.0,7.0));
    float sweep = exp(-pow((inside.x-0.30-0.19*sin(inside.y*3.1)
                           -0.15*(ubuf.lightX-0.5))*4.8,2.0));
    float back = exp(-pow((inside.x-0.76+0.13*inside.y)*7.0,2.0));
    float thickness = mix(0.32,1.36,face)+0.22*broad;
    vec3 absorption = -log(clamp(base,vec3(0.025),vec3(0.98)));
    vec3 transmission = exp(-absorption*thickness);
    float internal = 0.30+0.58*sweep+0.25*back+0.26*broad;
    vec3 c = transmission*internal*(0.48+0.52*ubuf.lightPower);
    // Fine, sparse inclusions suspended inside the colored stone.
    vec2 ip = inside*vec2(5.5,9.0);
    float cloud = fbm(ip+vec2(fbm(ip*0.6),fbm(ip*0.6+21.0))*1.6);
    float inclusion = smoothstep(0.61,0.83,cloud)
                      *ubuf.chaos*min(ubuf.grainStrength,1.5)*(1.0-diamond);
    c *= 1.0-0.22*inclusion;
    c += transmission*inclusion*0.075;
    // Fresnel reflection of a broad virtual studio light.
    float f0 = pow((ior-1.0)/(ior+1.0),2.0);
    float fresnel = f0+(1.0-f0)*pow(1.0-max(dot(fn,view),0.0),5.0);
    vec3 h = normalize(l+view);
    float polish = pow(max(dot(fn,h),0.0),mix(100.0,12.0,ubuf.roughness));
    float ribbon = exp(-pow((uv.x-ubuf.lightX+0.13*(uv.y-ubuf.lightY))*6.0,2.0));
    c += vec3(0.88,0.96,1.0)*fresnel*(0.08+0.40*ribbon)*ubuf.lightPower;
    c += vec3(0.90,0.97,1.0)*polish*mix(0.13,0.53,max(wx,wy))*ubuf.lightPower;
    // Thin polished perimeter and a single table/bevel junction.
    float junction = 1.0-smoothstep(0.0015,0.007,abs(edgeDist-bevel));
    float rim = 1.0-smoothstep(0.002,0.020,edgeDist);
    c += mix(transmission,vec3(1),0.38)*(0.10*junction+0.24*rim)*ubuf.lightPower;
    // A restrained spectral fringe for the diamond version only.
    vec3 spectrum = 0.5+0.5*cos(6.28318*(uv.y*0.85+uv.x*0.45
                    +ubuf.lightX*0.25+vec3(0.0,0.33,0.67)));
    c += spectrum*diamond*(junction*0.14+polish*max(wx,wy)*0.28)*ubuf.lightPower;
    return c;
}
vec3 amber(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p = uv*size/65.0;
    float cloud = fbm(p+vec2(fbm(p*0.8),fbm(p*0.7+12.0))*2.0);
    float veins = pow(0.5+0.5*sin(p.y*1.6+fbm(p*1.3)*9.0),8.0);
    vec2 bp = uv*size/21.0;
    vec2 cell = floor(bp);
    vec2 center = vec2(0.2)+0.6*vec2(hash(cell+4.0),hash(cell+18.0));
    float d = length(fract(bp)-center);
    float r = mix(0.035,0.15,hash(cell+43.0));
    float bubble = (1.0-smoothstep(0.02,0.055,abs(d-r)))*step(0.72,hash(cell));
    float dark = (1.0-smoothstep(r,r+0.035,d))*step(0.72,hash(cell));
    float diffuse = max(dot(n,l),0.0);
    float shine = pow(max(dot(n,normalize(l+vec3(0,0,1))),0.0),
                      mix(80.0,8.0,ubuf.roughness));
    vec3 c = mix(vec3(0.23,0.055,0.006),vec3(0.99,0.61,0.085),
                 smoothstep(0.14,0.78,cloud+0.11*veins));
    c *= (0.50+0.70*diffuse*ubuf.lightPower)*(1.0-0.50*dark*ubuf.grainStrength);
    c += vec3(0.95,0.62,0.16)*bubble*0.24*ubuf.grainStrength;
    c += vec3(1.0,0.88,0.56)*shine*0.52*ubuf.lightPower;
    return c;
}
vec3 linen(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 px = uv*size;
    float pitch = 11.0;
    float bend = (noise2(vec2(px.x/35.0,px.y/70.0))-0.5)*ubuf.chaos*2.0;
    float cord = (px.x+bend)/pitch;
    float x = fract(cord)*2.0-1.0;
    float relief = sqrt(max(0.0,1.0-x*x));
    float twist = sin(px.y*0.82+x*3.6+hash(vec2(floor(cord),9.0))*6.28);
    float ply = 0.5+0.5*twist;
    float fibre = noise2(vec2(px.x*1.6+px.y*0.55,px.y*0.22))-0.5;
    float lint = (hash(floor(px))-0.5)*0.09;
    vec3 fn = normalize(n+vec3(x*0.85,cos(px.y*0.82+x*3.6)*0.25,0));
    float light = max(dot(fn,l),0.0);
    vec3 c = vec3(0.69,0.61,0.46)*(0.40+0.63*light*ubuf.lightPower);
    c *= (0.48+0.52*relief)*(0.77+0.23*ply);
    c += vec3(fibre*0.14+lint)*ubuf.grainStrength;
    return c;
}
vec3 frost(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p = uv*size;
    float fine = noise2(p*0.85);
    float coarse = fbm(p/13.0);
    float ice = pow(max(0.0,1.0-abs(noise2(p/7.0)-0.5)*2.0),6.0);
    // Simulated diffuse transmission over an imaginary background.
    float glow = exp(-dot((uv-vec2(ubuf.lightX,ubuf.lightY))*vec2(2.0,1.3),
                          (uv-vec2(ubuf.lightX,ubuf.lightY))*vec2(2.0,1.3))*1.6);
    float diffuse = max(dot(n,l),0.0);
    vec3 c = mix(vec3(0.24,0.34,0.39),vec3(0.76,0.88,0.91),
                 clamp(0.35+glow*0.42*ubuf.lightPower+coarse*0.20,0.0,1.0));
    c *= 0.72+0.28*diffuse;
    c += vec3((fine-0.5)*0.18+ice*0.09)*ubuf.grainStrength;
    return c;
}
void main() {
    vec2 uv = qt_TexCoord0;
    vec2 size = max(ubuf.panelSize, vec2(1));
    float radius = min(14.0, min(size.x,size.y)*0.45);
    vec2 q = abs((uv-0.5)*size) - size*0.5 + radius;
    float sdf = length(max(q,0.0)) + min(max(q.x,q.y),0.0)-radius;
    float coverage = 1.0-smoothstep(-0.7,0.7,sdf);

    float columns = max(8.0, size.x*0.36);
    float warp = (noise2(vec2(uv.x*4.0,uv.y*8.0))-0.5)*3.0*ubuf.chaos;
    float x = uv.x*columns + warp;
    float y = uv.y*max(3.0,size.y/120.0);
    float grain = (noise2(vec2(x,y*ubuf.chaos+0.1))-0.5)*0.55
                + (noise2(vec2(x*2.7,y*2.0*ubuf.chaos+12.0))-0.5)*0.25
                + (noise2(vec2(x*6.2,y*4.0*ubuf.chaos+31.0))-0.5)*0.12;
    float angle = (uv.x*2.0-1.0)*ubuf.curvature*1.35;
    vec3 n = normalize(vec3(sin(angle),0.0,cos(angle)));
    // A broad light plus anisotropic specular highlight, not full PBR.
    vec3 l = normalize(vec3((ubuf.lightX-uv.x)*1.8,
                           (ubuf.lightY-uv.y)*0.85,0.95));
    vec3 h = normalize(l+vec3(0,0,1));
    vec3 tangent = normalize(vec3(n.z,0,-n.x));
    float ax = mix(0.10,0.62,ubuf.roughness);
    float ay = mix(ax,max(0.045,ax*0.20),ubuf.anisotropy);
    float hx = dot(h,tangent)/ax, hy = h.y/ay;
    float specular = exp(-(hx*hx+hy*hy));
    float diffuse = max(dot(n,l),0.0);
    vec3 base = ubuf.metalColor.rgb;
    vec3 col = base*(0.39+0.61*diffuse*ubuf.lightPower)
             + vec3(0.30)*specular*ubuf.lightPower
             + vec3(grain*ubuf.grainStrength);
    if (ubuf.materialMode > 0.5 && ubuf.materialMode < 2.5)
        col = crystal(uv,size,base,l,n,step(1.5,ubuf.materialMode));
    else if (ubuf.materialMode > 2.5 && ubuf.materialMode < 3.5)
        col = amber(uv,size,l,n);
    else if (ubuf.materialMode > 3.5 && ubuf.materialMode < 4.5)
        col = linen(uv,size,l,n);
    else if (ubuf.materialMode > 4.5)
        col = frost(uv,size,l,n);
    col *= 1.0 - 0.14*pow(abs(uv.x*2.0-1.0),5.0)*ubuf.curvature;
    col = clamp(col,0.0,1.0);
    float alpha = coverage*ubuf.qt_Opacity;
    fragColor = vec4(col*alpha,alpha);
}
