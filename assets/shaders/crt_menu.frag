#version 330

// Input from vertex shader
in vec2 fragTexCoord;
in vec4 fragColor;

// Output
out vec4 finalColor;

// Uniforms
uniform sampler2D texture0;
uniform float time;
uniform vec2 resolution;

// Pseudo-random noise based on position
float noise(vec2 p) {
    return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void main() {
    vec2 uv = fragTexCoord;
    
    // Apply subtle horizontal wobble distortion (CRT curve + signal jitter)
    float wobble = sin(time * 2.0 + uv.y * 20.0) * 0.001;
    uv.x += wobble;
    
    // CRT barrel distortion (subtle curve)
    vec2 centered = uv - 0.5;
    float dist = length(centered);
    float distortion = 1.0 + dist * dist * 0.03;
    uv = centered * distortion + 0.5;
    
    // Check bounds
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
        finalColor = vec4(0.0, 0.0, 0.0, 1.0);
        return;
    }
    
    // Chromatic aberration offsets (small shifts per channel)
    float aberrationAmount = 0.0015;
    float r = texture(texture0, uv + vec2(aberrationAmount, 0.0)).r;
    float g = texture(texture0, uv).g;
    float b = texture(texture0, uv - vec2(aberrationAmount, 0.0)).b;
    vec3 baseColor = vec3(r, g, b);
    
    // Add scanline effect with flicker
    float scanlineFreq = resolution.y * 0.5;
    float scanline = smoothstep(0.4, 0.6, fract(gl_FragCoord.y * 0.5));
    float flicker = 0.92 + 0.08 * sin(time * 15.0 + gl_FragCoord.y * 0.05);
    baseColor *= mix(0.92, flicker, scanline);
    
    // Add subtle grainy noise overlay
    float grain = noise(gl_FragCoord.xy * vec2(1.0, 10.0) + time * 20.0);
    baseColor += grain * 0.02;
    
    // Vignette around edges for focus and retro feel
    float vignetteDist = length(centered * 1.2);
    float vignette = smoothstep(0.9, 0.4, vignetteDist);
    baseColor *= vignette;
    
    // Subtle color tint (warm sepia-ish for nostalgic feel)
    baseColor *= vec3(1.02, 0.98, 0.95);
    
    // Apply original texture alpha
    float alpha = texture(texture0, fragTexCoord).a;
    
    finalColor = vec4(baseColor, alpha) * fragColor;
}
