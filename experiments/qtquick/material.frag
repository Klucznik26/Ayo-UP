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
    col *= 1.0 - 0.14*pow(abs(uv.x*2.0-1.0),5.0)*ubuf.curvature;
    col = clamp(col,0.0,1.0);
    float alpha = coverage*ubuf.qt_Opacity;
    fragColor = vec4(col*alpha,alpha);
}
