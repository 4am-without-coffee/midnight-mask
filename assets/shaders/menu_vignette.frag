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

void main()
{
    vec2 uv = fragTexCoord;
    
    // Sample base texture
    vec4 texColor = texture(texture0, uv);
    
    // Vignette effect - darken edges
    vec2 center = vec2(0.5, 0.5);
    float dist = distance(uv, center);
    float vignette = 1.0 - smoothstep(0.3, 0.9, dist);
    
    // Subtle color grading - slightly desaturated, cool tones
    vec3 color = texColor.rgb;
    float luminance = dot(color, vec3(0.299, 0.587, 0.114));
    color = mix(vec3(luminance), color, 0.85); // Slight desaturation
    
    // Add subtle blue tint for moody atmosphere
    color.b += 0.02;
    color.r -= 0.01;
    
    // Apply vignette
    color *= vignette;
    
    // Subtle film grain
    float grain = fract(sin(dot(uv * time * 0.1, vec2(12.9898, 78.233))) * 43758.5453);
    color += (grain - 0.5) * 0.015;
    
    // Subtle scanlines (very faint)
    float scanline = sin(uv.y * resolution.y * 2.0) * 0.02 + 1.0;
    color *= scanline;
    
    finalColor = vec4(color, texColor.a);
}
