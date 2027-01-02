// Draws an animated scene and writes raw yuv420p frames (BT.709, limited range) to stdout.
// Usage: render scene.txt first_frame frame_count
// The scene file lists drawing operations, bottom to top. See tilawat/templates for examples.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <map>
#include <memory>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

using std::string;
using std::vector;
static const float TAU = 6.28318530718f;

struct Image { int w, h; vector<float> p; };  // premultiplied RGBA, 0..1
struct Frame { int w, h; float t; vector<float> p; };  // RGB, 0..1; h shrinks while rows below are hidden
using Op = std::function<void(Frame&)>;

static uint32_t hash32(uint32_t x) {
    x ^= x >> 16; x *= 0x7feb352dU; x ^= x >> 15; x *= 0x846ca68bU; return x ^ (x >> 16);
}
static float rnd(uint32_t seed, uint32_t n) { return hash32(seed * 7919u + n * 104729u + 17u) / 4294967296.0f; }
static float smooth(float x) { x = std::clamp(x, 0.0f, 1.0f); return x * x * (3 - 2 * x); }

static Image load(const string& path, int w, int h) {
    vector<uint8_t> raw(size_t(w) * h * 4);
    std::ifstream f(path, std::ios::binary);
    if (!f.read((char*)raw.data(), raw.size())) { fprintf(stderr, "cannot read %s\n", path.c_str()); exit(1); }
    Image im{w, h, vector<float>(raw.size())};
    for (size_t i = 0; i < raw.size(); i++) im.p[i] = raw[i] / 255.0f;
    return im;
}

// Blend an image at a position with sub-pixel offsets.
static void blend(Frame& f, const Image& im, float x, float y, float alpha) {
    if (alpha <= 0) return;
    int ix = (int)std::floor(x), iy = (int)std::floor(y);
    float fx = x - ix, fy = y - iy;
    bool whole = fx < 1e-4f && fy < 1e-4f;
    float w00 = (1 - fx) * (1 - fy), w10 = fx * (1 - fy), w01 = (1 - fx) * fy, w11 = fx * fy;
    for (int Y = std::max(0, iy); Y < std::min(f.h, iy + im.h + 1); Y++) {
        int v = Y - iy;
        float* d = &f.p[size_t(Y) * f.w * 3];
        for (int X = std::max(0, ix); X < std::min(f.w, ix + im.w + 1); X++) {
            int u = X - ix;
            float c[4];
            if (whole) {
                if (u >= im.w || v >= im.h) continue;
                const float* s = &im.p[(size_t(v) * im.w + u) * 4];
                if (s[3] == 0) continue;
                for (int k = 0; k < 4; k++) c[k] = s[k] * alpha;
            } else {
                for (int k = 0; k < 4; k++) c[k] = 0;
                auto add = [&](int a, int b, float w) {
                    if (a < 0 || b < 0 || a >= im.w || b >= im.h) return;
                    const float* s = &im.p[(size_t(b) * im.w + a) * 4];
                    for (int k = 0; k < 4; k++) c[k] += s[k] * w * alpha;
                };
                add(u, v, w00); add(u - 1, v, w10); add(u, v - 1, w01); add(u - 1, v - 1, w11);
                if (c[3] == 0) continue;
            }
            float* q = d + X * 3;
            for (int k = 0; k < 3; k++) q[k] = q[k] * (1 - c[3]) + c[k];
        }
    }
}

struct Noise {  // smooth tiling noise
    int n = 512; vector<float> p;
    explicit Noise(uint32_t seed) : p(512 * 512, 0.0f) {
        float amp = 0.5f;
        for (int cells = 4; cells <= 64; cells *= 2, amp *= 0.5f, seed++)
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) {
                float gx = float(x) * cells / n, gy = float(y) * cells / n;
                int a = (int)gx, b = (int)gy;
                float u = smooth(gx - a), v = smooth(gy - b);
                auto g = [&](int i, int j) { return rnd(seed, uint32_t((j % cells) * cells + i % cells)); };
                p[y * n + x] += amp * ((g(a, b) * (1 - u) + g(a + 1, b) * u) * (1 - v) + (g(a, b + 1) * (1 - u) + g(a + 1, b + 1) * u) * v);
            }
    }
    float at(float x, float y) const {
        x -= std::floor(x / n) * n; y -= std::floor(y / n) * n;
        int a = (int)x % n, b = (int)y % n, c = (a + 1) % n, d = (b + 1) % n;
        float u = x - std::floor(x), v = y - std::floor(y);
        return (p[b * n + a] * (1 - u) + p[b * n + c] * u) * (1 - v) + (p[d * n + a] * (1 - u) + p[d * n + c] * u) * v;
    }
};

struct Spot { float x, y, r, a, phase, speed, vx, vy; };

static void dot(Frame& f, float x, float y, float r, const float* rgb, float a) {
    int R = (int)std::ceil(r * 2.5f);
    for (int Y = std::max(0, (int)y - R); Y <= std::min(f.h - 1, (int)y + R); Y++)
        for (int X = std::max(0, (int)x - R); X <= std::min(f.w - 1, (int)x + R); X++) {
            float d2 = ((X - x) * (X - x) + (Y - y) * (Y - y)) / (r * r);
            float g = a * std::exp(-d2 * 1.6f);
            float* q = &f.p[(size_t(Y) * f.w + X) * 3];
            for (int k = 0; k < 3; k++) q[k] += rgb[k] * g;
        }
}

int main(int argc, char** argv) {
    if (argc != 4) { fprintf(stderr, "usage: render scene.txt first_frame frame_count\n"); return 1; }
    int W = 0, H = 0; float fps = 25; bool dithered = true;
    std::map<string, std::shared_ptr<Image>> images;
    vector<Op> ops;
    // A frame equal to the one before is written again instead of drawn. That is safe when nothing moves and every
    // "level" (how visible a text or the whole picture is at a time) has the same value in both.
    bool moving = false;
    vector<std::function<float(float)>> levels;
    std::ifstream in(argv[1]);
    if (!in) { fprintf(stderr, "cannot read scene\n"); return 1; }
    for (string line; std::getline(in, line);) {
        std::istringstream s(line);
        string op, name;
        if (!(s >> op) || op[0] == '#') continue;
        static const std::set<string> still{"size", "flat", "image", "rows", "gradient", "layer", "show", "fade"};
        if (!still.count(op)) moving = true;
        if (op == "size") s >> W >> H >> fps;
        else if (op == "flat") dithered = false;  // for flat colours: no pattern, so still areas compress to nothing
        else if (op == "image") {
            string path; int w, h;
            s >> name >> w >> h >> std::ws; std::getline(s, path);
            images[name] = std::make_shared<Image>(load(path, w, h));
        } else if (op == "rows") {  // draw only the top rows from here on, because a later layer covers the rest
            int n; s >> n;
            ops.push_back([=](Frame& f) { f.h = n; });
        } else if (op == "gradient") {  // vertical: count, then y r g b for each stop
            int n; s >> n;
            vector<std::array<float, 4>> st(n);
            for (auto& a : st) s >> a[0] >> a[1] >> a[2] >> a[3];
            ops.push_back([=](Frame& f) {
                for (int y = 0; y < f.h; y++) {
                    int i = 0;
                    while (i + 2 < n && y > st[i + 1][0]) i++;
                    float u = std::clamp((y - st[i][0]) / (st[i + 1][0] - st[i][0]), 0.0f, 1.0f);
                    for (int x = 0; x < f.w; x++) for (int k = 0; k < 3; k++)
                        f.p[(size_t(y) * f.w + x) * 3 + k] = st[i][k + 1] * (1 - u) + st[i + 1][k + 1] * u;
                }
            });
        } else if (op == "glow") {  // cx cy rx ry r g b, how much it breathes, period
            float cx, cy, rx, ry, c[3], amp, per;
            s >> cx >> cy >> rx >> ry >> c[0] >> c[1] >> c[2] >> amp >> per;
            std::array<float, 3> col{c[0], c[1], c[2]};
            ops.push_back([=](Frame& f) {
                float a = 1 + amp * std::sin(TAU * f.t / per);
                vector<float> gx(f.w);
                for (int x = 0; x < f.w; x++) gx[x] = std::exp(-(x - cx) * (x - cx) / (rx * rx));
                for (int y = 0; y < f.h; y++) {
                    float g = a * std::exp(-(y - cy) * (y - cy) / (ry * ry));
                    if (g < 0.002f) continue;
                    float* q = &f.p[size_t(y) * f.w * 3];
                    for (int x = 0; x < f.w; x++) for (int k = 0; k < 3; k++) q[x * 3 + k] += col[k] * g * gx[x];
                }
            });
        } else if (op == "stars") {  // seed count y0 y1 r g b
            int seed, n; float y0, y1; std::array<float, 3> col;
            s >> seed >> n >> y0 >> y1 >> col[0] >> col[1] >> col[2];
            vector<Spot> v(n);
            for (int i = 0; i < n; i++) {
                float b = rnd(seed, i * 6 + 2);
                v[i] = {rnd(seed, i * 6) * W, y0 + (y1 - y0) * rnd(seed, i * 6 + 1), 0.8f + 1.3f * b * b * b, 0.2f + 0.7f * b * b,
                        rnd(seed, i * 6 + 3), 3 + 6 * rnd(seed, i * 6 + 4), 0, 0};
            }
            ops.push_back([=](Frame& f) {
                for (auto& p : v) dot(f, p.x, p.y, p.r, col.data(), p.a * (0.6f + 0.4f * std::sin(TAU * (f.t / p.speed + p.phase))));
            });
        } else if (op == "dust") {  // seed count y0 y1 rise r g b: slow floating specks
            int seed, n; float y0, y1, rise; std::array<float, 3> col;
            s >> seed >> n >> y0 >> y1 >> rise >> col[0] >> col[1] >> col[2];
            ops.push_back([=](Frame& f) {
                for (int i = 0; i < n; i++) {
                    float z = rnd(seed, i * 6), span = y1 - y0;
                    float u = rnd(seed, i * 6 + 1) + f.t * rise * (0.4f + z) / span; u -= std::floor(u);
                    float ph = rnd(seed, i * 6 + 2);
                    float x = rnd(seed, i * 6 + 3) * f.w + 35 * std::sin(TAU * (f.t / (14 + 10 * ph) + ph));
                    float a = std::sin(TAU / 2 * u) * (0.15f + 0.4f * z * z) * (0.7f + 0.3f * std::sin(TAU * (f.t / (3 + 4 * ph) + z)));
                    dot(f, x, y1 - u * span, 1.2f + 3.0f * z * z, col.data(), a);
                }
            });
        } else if (op == "mist") {  // seed y0 y1 scale speed strength r g b
            int seed; float y0, y1, sc, sp, st; std::array<float, 3> col;
            s >> seed >> y0 >> y1 >> sc >> sp >> st >> col[0] >> col[1] >> col[2];
            auto nz = std::make_shared<Noise>(seed);
            ops.push_back([=](Frame& f) {
                // drawn on a coarse grid, since mist has no fine detail
                const int G = 8; int gw = f.w / G + 2; vector<float> a(gw), b(gw);
                auto row = [&](int gy, vector<float>& r) {
                    float y = gy * G, e = std::sin(TAU / 2 * std::clamp((y - y0) / (y1 - y0), 0.0f, 1.0f));
                    for (int i = 0; i < gw; i++) {
                        float x = i * G;
                        float n = 0.6f * nz->at(x / sc + f.t * sp, y * 2.2f / sc) + 0.4f * nz->at(x * 1.7f / sc - f.t * sp * 0.6f + 91, y * 3.1f / sc + 37);
                        r[i] = e * st * smooth((n - 0.36f) / 0.32f);
                    }
                };
                for (int gy = std::max(0, (int)(y0 / G)); gy * G < std::min((float)f.h, y1); gy++) {
                    row(gy, a); row(gy + 1, b);
                    for (int j = 0; j < G && gy * G + j < f.h; j++) {
                        float v = j / (float)G; float* q = &f.p[size_t(gy * G + j) * f.w * 3];
                        for (int x = 0; x < f.w; x++) {
                            int i = x / G; float u = (x % G) / (float)G;
                            float m = (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v;
                            for (int k = 0; k < 3; k++) q[x * 3 + k] += (col[k] - q[x * 3 + k]) * m;
                        }
                    }
                }
            });
        } else if (op == "water") {  // y0 squeeze ripple brightness r g b: reflect everything drawn so far below y0
            float y0, k, amp, br; std::array<float, 3> tint;
            s >> y0 >> k >> amp >> br >> tint[0] >> tint[1] >> tint[2];
            ops.push_back([=](Frame& f) {
                static const float ww[5] = {0.12f, 0.23f, 0.30f, 0.23f, 0.12f};
                for (int y = (int)y0; y < f.h; y++) {
                    float d = (y - y0) / (f.h - y0), near = 1 / (d + 0.10f);  // ripples look smaller far away
                    float* q = &f.p[size_t(y) * f.w * 3];
                    for (int x = 0; x < f.w; x++) {
                        float a = std::sin(near * 37 + f.t * 1.3f + x * 0.009f), b = std::sin(near * 83 - f.t * 1.9f - x * 0.013f), c = std::sin(near * 151 + f.t * 2.7f + x * 0.023f);
                        float sx = std::clamp(x + amp * (0.15f + d) * (0.45f * a + 0.4f * b + 0.35f * c), 0.0f, f.w - 1.001f);
                        int i = (int)sx; float u = sx - i;
                        float m[3] = {0, 0, 0};
                        for (int n = 0; n < 5; n++) {  // smear upwards, as light does on water
                            float sy = std::clamp(y0 - 1 - (y - y0) * k + (n - 2) * 95 * d - amp * d * (a * b + 0.5f * c), 0.0f, y0 - 1.0f);
                            const float* z = &f.p[(size_t((int)sy) * f.w + i) * 3];
                            for (int g = 0; g < 3; g++) m[g] += ww[n] * (z[g] * (1 - u) + z[g + 3] * u);
                        }
                        float shade = br * (1 + 0.22f * b * c + 0.12f * a) * (1 - 0.3f * d);
                        for (int g = 0; g < 3; g++) q[x * 3 + g] = m[g] * shade + tint[g] * (1 - 0.5f * d);
                    }
                }
            });
        } else if (op == "fade") {  // seconds in, start of fade out, end: the whole picture from and to black
            float a, b, c; s >> a >> b >> c;
            auto level = [=](float t) { return std::min(smooth(t / a), smooth((c - t) / (c - b))); };
            levels.push_back(level);
            ops.push_back([=](Frame& f) {
                float g = level(f.t);
                if (g < 1) for (auto& v : f.p) v *= g;
            });
        } else if (op == "layer") {  // name x y opacity, sideways drift, period, phase
            float x, y, o, dx, per, ph;
            s >> name >> x >> y >> o >> dx >> per >> ph;
            auto im = images.at(name);
            if (dx) moving = true;
            ops.push_back([=](Frame& f) { blend(f, *im, x + (dx ? dx * std::sin(TAU * (f.t / per + ph)) : 0), y, o); });
        } else if (op == "move") {  // name x0 y0 x1 y1 seconds: a layer that travels once, slowing at both ends
            float x0, y0, x1, y1, d; s >> name >> x0 >> y0 >> x1 >> y1 >> d;
            auto im = images.at(name);
            ops.push_back([=](Frame& f) { float u = smooth(f.t / d); blend(f, *im, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 1); });
        } else if (op == "rays") {  // cx cy reach strength r g b: soft light beams from a point
            float cx, cy, reach, st; std::array<float, 3> col;
            s >> cx >> cy >> reach >> st >> col[0] >> col[1] >> col[2];
            ops.push_back([=](Frame& f) {
                const int G = 8; int gw = f.w / G + 2; vector<float> a(gw), b(gw);  // coarse grid, as for mist
                auto row = [&](int gy, vector<float>& r) {
                    for (int i = 0; i < gw; i++) {
                        float x = i * G - cx, y = gy * G - cy, d = std::sqrt(x * x + y * y), n = std::atan2(x, -y);
                        float v = 0.5f + 0.22f * std::sin(n * 9 + f.t * 0.11f) + 0.18f * std::sin(n * 17 - f.t * 0.17f + 1) + 0.10f * std::sin(n * 31 + f.t * 0.23f + 2);
                        r[i] = st * smooth(v) * smooth(d / 160) * std::exp(-2.2f * d / reach) * smooth(1.4f - d / reach);
                    }
                };
                row(0, b);
                for (int gy = 0; gy * G < f.h; gy++) {
                    std::swap(a, b); row(gy + 1, b);
                    for (int j = 0; j < G && gy * G + j < f.h; j++) {
                        float v = j / (float)G; float* q = &f.p[size_t(gy * G + j) * f.w * 3];
                        for (int x = 0; x < f.w; x++) {
                            int i = x / G; float u = (x % G) / (float)G;
                            float m = (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v;
                            for (int k = 0; k < 3; k++) q[x * 3 + k] += col[k] * m;
                        }
                    }
                }
            });
        } else if (op == "spin") {  // name cx cy opacity degrees_per_second
            float cx, cy, o, dps; s >> name >> cx >> cy >> o >> dps;
            auto im = images.at(name);
            ops.push_back([=](Frame& f) {
                float a = f.t * dps * TAU / 360, c = std::cos(a), n = std::sin(a), R = im->w / 2.0f - 1;
                for (int y = std::max(0, (int)(cy - R)); y < std::min((float)f.h, cy + R); y++) {
                    float dy = y - cy, half = std::sqrt(std::max(0.0f, R * R - dy * dy));
                    for (int x = std::max(0, (int)(cx - half)); x < std::min((float)f.w, cx + half); x++) {
                        float dx = x - cx, u = dx * c + dy * n + R, v = -dx * n + dy * c + R;
                        int i = (int)u, j = (int)v;
                        if (i < 0 || j < 0 || i + 1 >= im->w || j + 1 >= im->h) continue;
                        float p = u - i, q = v - j; const float* s0 = &im->p[(size_t(j) * im->w + i) * 4]; const float* s1 = s0 + im->w * 4;
                        float col[4];
                        for (int k = 0; k < 4; k++) col[k] = ((s0[k] * (1 - p) + s0[k + 4] * p) * (1 - q) + (s1[k] * (1 - p) + s1[k + 4] * p) * q) * o;
                        float* d = &f.p[(size_t(y) * f.w + x) * 3];
                        for (int k = 0; k < 3; k++) d[k] = d[k] * (1 - col[3]) + col[k];
                    }
                }
            });
        } else if (op == "silk") {  // name, wave height, wave length, period, sheen strength, sheen period: a full-size rippling layer
            float amp, len, per, sh, sper; s >> name >> amp >> len >> per >> sh >> sper;
            auto im = images.at(name);
            ops.push_back([=](Frame& f) {
                vector<int> iy(f.w); vector<float> fy(f.w);
                for (int x = 0; x < f.w; x++) {
                    float d = amp * (0.7f * std::sin(TAU * (x / len - f.t / per)) + 0.3f * std::sin(TAU * (x / (len * 0.43f) + f.t / (per * 1.7f))));
                    float o = (im->h - f.h) / 2.0f;
                    iy[x] = (int)std::floor(o - d); fy[x] = o - d - iy[x];
                }
                float span = f.w + f.h * 0.5f + 1200, pos = std::fmod(f.t / sper, 1.0f) * span - 600;
                vector<float> gl((size_t)(f.w + f.h));
                for (size_t i = 0; i < gl.size(); i++) { float g = (i - pos) / 170.0f; gl[i] = sh * std::exp(-g * g); }
                for (int y = 0; y < f.h; y++) {
                    float* q = &f.p[size_t(y) * f.w * 3];
                    for (int x = 0; x < f.w; x++) {
                        int v = y + iy[x]; if (v < 0 || v + 1 >= im->h) continue;
                        const float* s0 = &im->p[(size_t(v) * im->w + x) * 4]; const float* s1 = s0 + im->w * 4;
                        float w = fy[x], a = s0[3] * (1 - w) + s1[3] * w;
                        if (a == 0) continue;
                        float g = 1 + gl[x + y / 2];
                        for (int k = 0; k < 3; k++) q[x * 3 + k] = q[x * 3 + k] * (1 - a) + (s0[k] * (1 - w) + s1[k] * w) * g;
                    }
                }
            });
        } else if (op == "drift") {  // name y speed opacity mask: a layer that repeats sideways, such as clouds. The mask, or -, keeps it off things in front
            float y0, sp, o; string mask; s >> name >> y0 >> sp >> o >> mask;
            auto im = images.at(name), mk = mask == "-" ? nullptr : images.at(mask);
            ops.push_back([=](Frame& f) {
                float at = std::fmod(-f.t * sp, (float)im->w); if (at < 0) at += im->w;
                int i0 = (int)at; float u = at - i0;
                for (int y = std::max(0, (int)y0); y < std::min(f.h, (int)y0 + im->h); y++) {
                    const float* s0 = &im->p[size_t(y - (int)y0) * im->w * 4]; float* q = &f.p[size_t(y) * f.w * 3];
                    for (int x = 0; x < f.w; x++) {
                        float m = mk ? mk->p[(size_t(y) * mk->w + x) * 4 + 3] * o : o;
                        if (m <= 0) continue;
                        const float* a = s0 + (i0 + x) % im->w * 4; const float* b = s0 + (i0 + x + 1) % im->w * 4;
                        float al = (a[3] * (1 - u) + b[3] * u) * m;
                        for (int k = 0; k < 3; k++) q[x * 3 + k] = q[x * 3 + k] * (1 - al) + (a[k] * (1 - u) + b[k] * u) * m;
                    }
                }
            });
        } else if (op == "ripple" || op == "sway") {  // mask strength size period: moves what is drawn so far, as far as the mask allows
            float amp, len, per; s >> name >> amp >> len >> per;
            auto mk = images.at(name); bool water = op == "ripple";
            int top = mk->h, low = 0;
            for (int y = 0; y < mk->h; y++) for (int x = 0; x < mk->w; x += 4) if (mk->p[(size_t(y) * mk->w + x) * 4 + 3] > 0) { top = std::min(top, y); low = y + 1; break; }
            ops.push_back([=](Frame& f) {
                int a = std::max(0, top - 40), b = std::min(f.h, low + 40);
                if (b <= a) return;
                vector<float> was(f.p.begin() + size_t(a) * f.w * 3, f.p.begin() + size_t(b) * f.w * 3);
                float t = TAU * f.t / per;
                for (int y = top; y < std::min(f.h, low); y++) {
                    float* q = &f.p[size_t(y) * f.w * 3]; const float* m = &mk->p[size_t(y) * mk->w * 4];
                    float near = 0.35f + 0.65f * (y - top) / std::max(1, low - top), l = len * near;
                    for (int x = 0; x < f.w; x++) {
                        float g = m[x * 4 + 3]; if (g <= 0) continue;
                        float dx, dy;
                        if (water) {  // long flat waves, larger towards the viewer
                            float w = std::sin(TAU * y / l + t + 2.2f * std::sin(x / (l * 5) + t * 0.31f)), v = std::sin(TAU * y / (l * 0.43f) - t * 1.7f + x / (l * 1.9f));
                            dx = amp * g * near * (0.65f * w + 0.35f * v); dy = 0.45f * amp * g * near * (0.5f * v + 0.5f * std::sin(TAU * x / (l * 4.1f) + t * 1.3f + y / l));
                        } else {  // gusts that travel across
                            float gust = 0.55f + 0.45f * std::sin(x / (len * 3.1f) - t * 0.37f);
                            dx = amp * g * gust * (0.7f * std::sin(x / len - t) + 0.3f * std::sin(x / (len * 0.37f) - t * 2.3f + y / len)); dy = -0.12f * std::fabs(dx);
                        }
                        float sx = std::clamp(x + dx, 0.0f, f.w - 1.001f), sy = std::clamp(y + dy - a, 0.0f, b - a - 1.001f);
                        int i = (int)sx, j = (int)sy; float u = sx - i, v = sy - j;
                        const float* z = &was[(size_t(j) * f.w + i) * 3]; const float* n = z + f.w * 3;
                        for (int k = 0; k < 3; k++) q[x * 3 + k] = (z[k] * (1 - u) + z[k + 3] * u) * (1 - v) + (n[k] * (1 - u) + n[k + 3] * u) * v;
                    }
                }
            });
        } else if (op == "shimmer") {  // seed mask amount wide tall speed: light that comes and goes in places, such as northern lights or water rays
            int seed; float amt, wide, tall, sp; s >> seed >> name >> amt >> wide >> tall >> sp;
            auto mk = images.at(name); auto nz = std::make_shared<Noise>(seed);
            ops.push_back([=](Frame& f) {
                const int G = 8; int gw = f.w / G + 2; vector<float> a(gw), b(gw);
                auto row = [&](int gy, vector<float>& r) {
                    for (int i = 0; i < gw; i++) {
                        float x = i * G / wide * 64, y = gy * G / tall * 64;
                        r[i] = 0.5f * (nz->at(x + f.t * sp, y + f.t * sp * 0.3f) + nz->at(x * 1.3f - f.t * sp * 0.8f + 200, y * 1.1f + 77)) - 0.48f;
                    }
                };
                row(0, b);
                for (int gy = 0; gy * G < f.h; gy++) {
                    std::swap(a, b); row(gy + 1, b);
                    for (int j = 0; j < G && gy * G + j < f.h; j++) {
                        int y = gy * G + j; float v = j / (float)G; float* q = &f.p[size_t(y) * f.w * 3]; const float* m = &mk->p[size_t(y) * mk->w * 4];
                        for (int x = 0; x < f.w; x++) {
                            if (m[x * 4 + 3] <= 0) continue;
                            int i = x / G; float u = (x % G) / (float)G;
                            float n = (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v;
                            float g = std::max(0.0f, 1 + 2 * amt * n * m[x * 4 + 3]);
                            for (int k = 0; k < 3; k++) q[x * 3 + k] *= g;
                        }
                    }
                }
            });
        } else if (op == "glint") {  // x0 y0 x1 y1 seconds period start radius r g b: a spark of light that runs along an edge, then waits
            float x0, y0, x1, y1, d, per, st, r; std::array<float, 3> col;
            s >> x0 >> y0 >> x1 >> y1 >> d >> per >> st >> r >> col[0] >> col[1] >> col[2];
            ops.push_back([=](Frame& f) {
                float at = std::fmod(f.t - st + per * 1000, per) / d; if (at >= 1) return;
                float u = smooth(at), cx = x0 + (x1 - x0) * u, cy = y0 + (y1 - y0) * u, a = std::sin(TAU / 2 * at), tilt = (y1 - y0) / (std::fabs(x1 - x0) + 1e-3f) * (x1 < x0 ? -1 : 1);
                for (int y = std::max(0, (int)(cy - 3 * r)); y < std::min((float)f.h, cy + 3 * r); y++)
                    for (int x = std::max(0, (int)(cx - 9 * r)); x < std::min((float)f.w, cx + 9 * r); x++) {
                        float dx = (x - cx) / r, dy = (y - cy - (x - cx) * tilt) / r, d2 = dx * dx + dy * dy;
                        float g = a * (0.55f * std::exp(-d2 * 1.4f) + 1.2f * std::exp(-d2 * 40) + 0.8f * std::exp(-dx * dx / 9 - dy * dy * 500) + 0.35f * std::exp(-dy * dy / 0.6f - dx * dx * 700));
                        if (g < 0.003f) continue;
                        float* q = &f.p[(size_t(y) * f.w + x) * 3];
                        for (int k = 0; k < 3; k++) q[k] += col[k] * g;
                    }
            });
        } else if (op == "rain") {  // seed count y1 length speed slant strength r g b
            int seed, n; float y1, len, sp, sl, st; std::array<float, 3> col;
            s >> seed >> n >> y1 >> len >> sp >> sl >> st >> col[0] >> col[1] >> col[2];
            ops.push_back([=](Frame& f) {
                for (int i = 0; i < n; i++) {
                    float z = rnd(seed, i * 5), l = len * (0.35f + 0.65f * z), v = sp * (0.55f + 0.45f * z), span = y1 + 2 * l;
                    float c = rnd(seed, i * 5 + 1) + f.t * v / span; int turn = (int)c; float y = (c - turn) * span - l;
                    float x = rnd(seed + turn, i * 5 + 2) * (f.w + y1 * sl) - y1 * sl + y * sl, a = st * (0.25f + 0.75f * z * z);
                    for (int j = std::max(0, (int)y); j < std::min({(float)f.h, y1, y + l}); j++) {
                        float u = (j - y) / l, xx = x + (j - y) * sl, g = a * std::sin(TAU / 2 * u); int k0 = (int)std::floor(xx); float w = xx - k0;
                        for (int e = 0; e < 2; e++) if (k0 + e >= 0 && k0 + e < f.w) {
                            float* q = &f.p[(size_t(j) * f.w + k0 + e) * 3]; float h = g * (e ? w : 1 - w);
                            for (int k = 0; k < 3; k++) q[k] += (col[k] - q[k]) * h;
                        }
                    }
                }
            });
        } else if (op == "leaves") {  // name seed count y0 y1 speed wind: a small square picture, falling and turning
            int seed, n; float y0, y1, sp, wind; s >> name >> seed >> n >> y0 >> y1 >> sp >> wind;
            auto im = images.at(name);
            ops.push_back([=](Frame& f) {
                float R0 = im->w / 2.0f - 1;
                for (int i = 0; i < n; i++) {
                    float z = rnd(seed, i * 6), k = 0.35f + 0.65f * z, R = R0 * k, span = y1 - y0 + 2 * R0, p1 = rnd(seed, i * 6 + 2), p2 = rnd(seed, i * 6 + 3);
                    float c = rnd(seed, i * 6 + 1) + f.t * sp * (0.5f + 0.5f * z) / span; int turn = (int)c; float y = y0 - R0 + (c - turn) * span;
                    float x = rnd(seed + turn, i * 6 + 4) * (f.w + 300) - 150 + wind * (c - turn) * span + 60 * std::sin(TAU * (f.t / (4 + 4 * p1) + p2));
                    float an = TAU * (p1 + f.t * (p2 - 0.5f) * 0.35f) + 0.8f * std::sin(TAU * f.t / (3 + 3 * p2)), flip = 0.35f + 0.65f * std::fabs(std::cos(TAU * (f.t / (6 + 5 * p1) + p1)));
                    float cs = std::cos(an) / k, sn = std::sin(an) / k, fade = std::min(1.0f, std::min(y - y0 + R0, y1 - y) / 90);
                    if (fade <= 0) continue;
                    for (int Y = std::max(0, (int)(y - R)); Y < std::min((float)f.h, y + R); Y++) for (int X = std::max(0, (int)(x - R)); X < std::min((float)f.w, x + R); X++) {
                        float dx = X - x, dy = Y - y, u = dx * cs + dy * sn + R0, v = (-dx * sn + dy * cs) / flip + R0; int a = (int)u, b = (int)v;
                        if (u < 0 || v < 0 || a + 1 >= im->w || b + 1 >= im->h) continue;
                        float p = u - a, q = v - b; const float* s0 = &im->p[(size_t(b) * im->w + a) * 4]; const float* s1 = s0 + im->w * 4; float col[4];
                        for (int g = 0; g < 4; g++) col[g] = ((s0[g] * (1 - p) + s0[g + 4] * p) * (1 - q) + (s1[g] * (1 - p) + s1[g + 4] * p) * q) * fade;
                        float* d = &f.p[(size_t(Y) * f.w + X) * 3];
                        for (int g = 0; g < 3; g++) d[g] = d[g] * (1 - col[3]) + col[g];
                    }
                }
            });
        } else if (op == "bubbles") {  // name seed count y0 y1 speed: a small picture that rises from y0 to y1
            int seed, n; float y0, y1, sp; s >> name >> seed >> n >> y0 >> y1 >> sp;
            auto im = images.at(name);
            ops.push_back([=](Frame& f) {
                for (int i = 0; i < n; i++) {
                    float z = rnd(seed, i * 4), k = 0.15f + 0.7f * z * z, w = im->w * k, span = y0 - y1 + im->h, ph = rnd(seed, i * 4 + 1);
                    float c = rnd(seed, i * 4 + 2) + f.t * sp * (0.5f + z) / span; int turn = (int)c;
                    float y = y0 - (c - turn) * span, x = rnd(seed + turn, i * 4 + 3) * f.w + 14 * std::sin(TAU * (f.t / (2.5f + 2 * ph) + ph));
                    for (int Y = std::max(0, (int)y); Y < std::min((float)f.h, y + w); Y++) for (int X = std::max(0, (int)x); X < std::min((float)f.w, x + w); X++) {
                        int a = (int)((X - x) / k), b = (int)((Y - y) / k);
                        if (a < 0 || b < 0 || a >= im->w || b >= im->h) continue;
                        const float* s0 = &im->p[(size_t(b) * im->w + a) * 4]; float* d = &f.p[(size_t(Y) * f.w + X) * 3];
                        for (int g = 0; g < 3; g++) d[g] = d[g] * (1 - s0[3]) + s0[g];
                    }
                }
            });
        } else if (op == "glass") {  // clear seed beads runners: rain drops on a window. clear is the view without fog, seen upside down inside each drop
            int seed, nb, nr; s >> name >> seed >> nb >> nr;
            auto im = images.at(name);
            ops.push_back([=](Frame& f) {
                auto see = [&](float x, float y, int k) {
                    int a = std::clamp((int)x, 0, im->w - 1), b = std::clamp((int)y, 0, im->h - 1);
                    return im->p[(size_t(b) * im->w + a) * 4 + k];
                };
                auto drop = [&](float cx, float cy, float rx, float ry, float seen) {
                    if (rx < 0.8f || seen <= 0) return;
                    for (int Y = std::max(0, (int)(cy - ry - 1)); Y <= std::min(f.h - 1.0f, cy + ry + 1); Y++) for (int X = std::max(0, (int)(cx - rx - 1)); X <= std::min(f.w - 1.0f, cx + rx + 1); X++) {
                        float v = (Y - cy) / ry, u = (X - cx) / (rx * (1 - 0.22f * std::max(0.0f, -v))), d = std::sqrt(u * u + v * v);  // narrower at the top
                        float a = seen * std::clamp((1 - d) * rx * 0.8f, 0.0f, 1.0f); if (a <= 0) continue;
                        float bend = 110 + 9 * rx, dim = 0.95f - 0.62f * d * d * d + 0.35f * v * d, hx = u + 0.38f, hy = v + 0.45f;
                        float shine = 0.55f * std::exp(-(hx * hx + hy * hy) * 16) * std::min(1.0f, rx / 6);
                        float* q = &f.p[(size_t(Y) * f.w + X) * 3];
                        for (int k = 0; k < 3; k++) q[k] += (see(cx - u * bend, cy - v * bend, k) * 1.25f * dim + shine - q[k]) * a;
                    }
                };
                for (int i = 0; i < nb; i++) {  // still drops: they grow, stay and dry
                    float life = 14 + 16 * rnd(seed, i * 5), c = rnd(seed, i * 5 + 1) + f.t / life; int turn = (int)c; float u = c - turn, z = rnd(seed + turn, i * 5 + 2);
                    float r = (2.2f + 15 * z * z * z) * smooth(u * 5);
                    drop(rnd(seed + turn, i * 5 + 3) * f.w, rnd(seed + turn, i * 5 + 4) * f.h, r, r * 1.12f, smooth((1 - u) * 6));
                }
                for (int i = 0; i < nr; i++) {  // running drops: they stop and go, and leave a clear track with small beads
                    float ph = rnd(seed + 99, i * 4), time = 9 + 11 * rnd(seed + 99, i * 4 + 1), c = ph + f.t / time; int turn = (int)c; float u = c - turn;
                    int id = seed + 200 + turn * 7; float R = 13 + 10 * rnd(id, i * 4), x0 = (i + 0.15f + 0.7f * rnd(id, i * 4 + 1)) / nr * f.w, w = 6 + 16 * rnd(id, i * 4 + 2), top = -0.1f + 0.35f * rnd(id, i * 4 + 3);
                    auto path = [&](float y) { return x0 + w * std::sin(y * 0.011f + ph * 40) + 0.4f * w * std::sin(y * 0.031f + ph * 90); };
                    // the speed is 1 + 0.30 cos + 0.68 cos: nearly still at times, but never below zero, as water does not climb
                    float go = u + 0.30f / TAU * std::sin(u * TAU) * std::sin(ph * 50) + 0.68f / (5 * TAU) * std::sin(u * TAU * 5), start = top * f.h, y = start + go * (f.h * 1.15f - start), tail = std::min(620.0f, std::max(0.0f, y - start));
                    float seen = smooth(u * 14);
                    for (int Y = std::max(0, (int)(y - tail)); Y < std::min((float)f.h, y); Y++) {
                        float g = 1 - (y - Y) / 620, half = R * (0.35f + 0.5f * g), px = path(Y);
                        for (int X = std::max(0, (int)(px - half)); X <= std::min(f.w - 1.0f, px + half); X++) {
                            float e = (X - px) / half, a = 0.75f * g * smooth((1 - std::fabs(e)) * 2.2f) * seen; float* q = &f.p[(size_t(Y) * f.w + X) * 3];
                            for (int k = 0; k < 3; k++) q[k] += (see(X + e * 26, Y, k) * (1.05f + 0.18f * e) - q[k]) * a;
                        }
                    }
                    for (int b = (int)((y - tail) / 34) + 1; b * 34 < y - R * 1.6f; b++) {
                        float z = rnd(id + 31, b), by = b * 34 + 14 * z, g = 1 - (y - by) / 620; if (z < 0.35f) continue;
                        float r = (2.0f + 5.0f * z) * smooth(g * 2.5f); drop(path(by) + (rnd(id + 32, b) - 0.5f) * R * 0.7f, by, r, r * 1.1f, seen);
                    }
                    drop(path(y), y, R, R * 1.32f, seen);
                }
            });
        } else if (op == "bar") {  // x0 x1 y height r g b seconds: a line that fills from x0 to x1, with a round end
            float x0, x1, y, h, r, g, b, d; s >> x0 >> x1 >> y >> h >> r >> g >> b >> d; moving = true;
            ops.push_back([=](Frame& f) {
                float e = x0 + (x1 - x0) * std::clamp(f.t / d, 0.0f, 1.0f), lo = std::min(x0, e), hi = std::max(x0, e), R = h * 1.7f;
                for (int Y = std::max(0, (int)(y - R - 1)); Y <= std::min(f.h - 1.0f, y + R + 1); Y++) for (int X = std::max(0, (int)(lo - R - 1)); X <= std::min(f.w - 1.0f, hi + R + 1); X++) {
                    float near = std::clamp((float)X, lo, hi), a = std::clamp(h / 2 - std::hypot(X - near, Y - y) + 0.5f, 0.0f, 1.0f);
                    a = std::max(a, std::clamp(R - std::hypot(X - e, Y - y) + 0.5f, 0.0f, 1.0f));
                    float* q = &f.p[(size_t(Y) * f.w + X) * 3]; q[0] += (r - q[0]) * a; q[1] += (g - q[1]) * a; q[2] += (b - q[2]) * a;
                }
            });
        } else if (op == "wipe") {  // name x y from until fade: like show, but text comes in from the right, as it is read
            float x, y, a, b, fade; s >> name >> x >> y >> a >> b >> fade; moving = true;
            auto im = images.at(name);
            ops.push_back([=](Frame& f) {
                if (f.t < a || f.t > b) return;
                float out = smooth((b - f.t) / fade), in = (f.t - a) / (fade * 2.2f), soft = 420, edge = im->w - in * (im->w + soft);
                if (in >= 1) { blend(f, *im, x, y, out); return; }
                int x0 = (int)x, y0 = (int)y;
                for (int Y = std::max(0, y0); Y < std::min(f.h, y0 + im->h); Y++) for (int u = std::max(0, std::max(-x0, (int)edge)); u < std::min(im->w, f.w - x0); u++) {
                    const float* c = &im->p[(size_t(Y - y0) * im->w + u) * 4]; if (c[3] == 0) continue;
                    float g = out * smooth((u - edge) / soft); float* q = &f.p[(size_t(Y) * f.w + x0 + u) * 3];
                    for (int k = 0; k < 3; k++) q[k] = q[k] * (1 - c[3] * g) + c[k] * g;
                }
            });
        } else if (op == "show") {  // name x y from until fade: text that appears for a while
            float x, y, a, b, fade; s >> name >> x >> y >> a >> b >> fade;
            auto im = images.at(name);
            auto level = [=](float t) { return t < a || t > b ? 0.0f : std::min(smooth((t - a) / fade), smooth((b - t) / fade)); };
            levels.push_back(level);
            ops.push_back([=](Frame& f) { blend(f, *im, x, y, level(f.t)); });
        } else { fprintf(stderr, "unknown operation %s\n", op.c_str()); return 1; }
        if (s.fail()) { fprintf(stderr, "bad line: %s\n", line.c_str()); return 1; }
    }

    int first = atoi(argv[2]), count = atoi(argv[3]);
    unsigned T = std::max(1u, std::thread::hardware_concurrency());
    std::mutex m; std::condition_variable cv;
    std::map<int, vector<uint8_t>> done;
    vector<float> dither(size_t(W) * H);  // a fixed pattern that hides banding in dark gradients
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        float d = 52.9829189f * std::fmod(0.06711056f * x + 0.00583715f * y, 1.0f);
        dither[size_t(y) * W + x] = dithered ? d - std::floor(d) : 0.5f;
    }
    auto repeats = [&](int i) {
        if (moving || i == 0) return false;
        float t = (first + i) / fps, before = (first + i - 1) / fps;
        return std::all_of(levels.begin(), levels.end(), [&](auto& l) { return l(t) == l(before); });
    };
    std::atomic<int> next{0}; int written = 0;
    auto work = [&] {
        Frame f{W, H, 0, vector<float>(size_t(W) * H * 3)};
        for (int i; (i = next++) < count;) {
            { std::unique_lock<std::mutex> l(m); cv.wait(l, [&] { return i < written + int(T) * 3; }); }
            if (repeats(i)) {
                { std::lock_guard<std::mutex> l(m); done[i] = {}; }
                cv.notify_all();
                continue;
            }
            f.t = (first + i) / fps; f.h = H;
            for (auto& o : ops) o(f);
            vector<uint8_t> out(size_t(W) * H * 3 / 2);
            uint8_t *Yp = out.data(), *U = Yp + size_t(W) * H, *V = U + size_t(W) * H / 4;
            vector<float> cb(W / 2), cr(W / 2);
            for (int y = 0; y < H; y++) {
                const float* q = &f.p[size_t(y) * W * 3];
                if (y % 2 == 0) { std::fill(cb.begin(), cb.end(), 0.0f); std::fill(cr.begin(), cr.end(), 0.0f); }
                for (int x = 0; x < W; x++) {
                    float r = std::min(1.0f, q[x * 3]), g = std::min(1.0f, q[x * 3 + 1]), b = std::min(1.0f, q[x * 3 + 2]);
                    float l = 0.2126f * r + 0.7152f * g + 0.0722f * b;
                    Yp[size_t(y) * W + x] = (uint8_t)std::clamp(16 + 219 * l + dither[size_t(y) * W + x], 16.0f, 235.0f);
                    cb[x / 2] += (b - l) / 1.8556f; cr[x / 2] += (r - l) / 1.5748f;
                }
                if (y % 2) for (int x = 0; x < W / 2; x++) {
                    U[size_t(y / 2) * (W / 2) + x] = (uint8_t)std::clamp(128 + 224 * cb[x] / 4 + 0.5f, 16.0f, 240.0f);
                    V[size_t(y / 2) * (W / 2) + x] = (uint8_t)std::clamp(128 + 224 * cr[x] / 4 + 0.5f, 16.0f, 240.0f);
                }
            }
            { std::lock_guard<std::mutex> l(m); done[i] = std::move(out); }
            cv.notify_all();
        }
    };
    vector<std::thread> pool;
    for (unsigned i = 0; i < T; i++) pool.emplace_back(work);
    bool ok = true;
    vector<uint8_t> out;
    for (int i = 0; i < count; i++) {
        { std::unique_lock<std::mutex> l(m); cv.wait(l, [&] { return done.count(i); }); if (!done[i].empty()) out = std::move(done[i]); done.erase(i); }
        ok = ok && fwrite(out.data(), 1, out.size(), stdout) == out.size();
        { std::lock_guard<std::mutex> l(m); written = i + 1; }
        cv.notify_all();
    }
    for (auto& t : pool) t.join();
    return ok ? 0 : 1;
}
