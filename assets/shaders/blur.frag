#version 330

// Blur shader for dialogue mode
// Creates a Gaussian blur effect

in vec2 fragTexCoord;
in vec4 fragColor;

uniform sampler2D texture0;
uniform vec2 resolution;
uniform float blurAmount;  // 0.0 = no blur, 1.0 = full blur

out vec4 finalColor;

void main() {
    // Early exit if no blur
    if (blurAmount <= 0.0) {
        finalColor = texture(texture0, fragTexCoord);
        return;
    }
    
    vec2 texelSize = 1.0 / resolution;
    vec4 color = vec4(0.0);
    
    // Gaussian weights for 9x9 kernel
    float weights[9] = float[](
        0.016216, 0.054054, 0.121622,
        0.194595, 0.227027, 0.194595,
        0.121622, 0.054054, 0.016216
    );
    
    float total = 0.0;
    float radius = blurAmount * 5.0; // Max blur radius
    
    // Horizontal blur
    for (int i = -4; i <= 4; i++) {
        vec2 offset = vec2(float(i) * radius * texelSize.x, 0.0);
        float weight = weights[i + 4];
        color += texture(texture0, fragTexCoord + offset) * weight;
        total += weight;
    }
    
    color /= total;
    
    // Vertical blur (simplified - in production you'd do two passes)
    vec4 finalBlur = vec4(0.0);
    total = 0.0;
    
    for (int i = -4; i <= 4; i++) {
        vec2 offset = vec2(0.0, float(i) * radius * texelSize.y);
        float weight = weights[i + 4];
        finalBlur += color * weight;
        total += weight;
    }
    
    finalBlur /= total;
    
    // Mix original with blur based on blurAmount
    vec4 original = texture(texture0, fragTexCoord);
    finalColor = mix(original, finalBlur, blurAmount);
}
