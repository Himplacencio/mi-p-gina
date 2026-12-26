// El motor de Eclipse: abre un modelo con llama.cpp y escribe la respuesta de a pedazos. Corre en un proceso aparte (ver Motor.java).
#include <jni.h>
#include <android/log.h>
#include <atomic>
#include <string>
#include <vector>
#include "llama.h"
#include "ggml-backend.h"

static llama_model *modelo = nullptr;
static llama_context *ctx = nullptr;
static std::vector<llama_token> dentro;          // lo que la IA ya leyó de esta charla: no se vuelve a leer
static std::atomic<bool> para{false};

static void registro(ggml_log_level n, const char *t, void *) { if (n >= GGML_LOG_LEVEL_WARN && n != GGML_LOG_LEVEL_CONT) __android_log_write(ANDROID_LOG_WARN, "Eclipse", t); }
static std::string texto(JNIEnv *e, jstring s) { const char *c = e->GetStringUTFChars(s, nullptr); std::string r(c); e->ReleaseStringUTFChars(s, c); return r; }
static void cierra() { if (ctx) llama_free(ctx); if (modelo) llama_model_free(modelo); ctx = nullptr; modelo = nullptr; dentro.clear(); }

// Hasta dónde llega el texto sin cortar una letra por la mitad (las tildes y los emojis ocupan varios bytes)
static size_t entero(const std::string &s) {
    size_t n = s.size(), i = n;
    while (i > 0 && n - i < 4) { unsigned char c = s[--i]; if ((c & 0xC0) == 0x80) continue; size_t l = c < 0x80 ? 1 : c >= 0xF0 ? 4 : c >= 0xE0 ? 3 : 2; return i + l <= n ? n : i; }
    return n;
}
static bool lee(std::vector<llama_token> &t, size_t desde) {
    for (size_t i = desde; i < t.size(); i += 256) {
        if (para) return false;
        int n = (int) std::min<size_t>(256, t.size() - i);
        if (llama_decode(ctx, llama_batch_get_one(t.data() + i, n)) != 0) return false;
        dentro.insert(dentro.end(), t.begin() + i, t.begin() + i + n);
    }
    return true;
}

extern "C" JNIEXPORT jstring JNICALL Java_com_moonoslinux_eclipse_Motor_abre(JNIEnv *e, jclass, jstring carpeta, jstring archivo, jint hilos, jint memoria) {
    static bool listo = false;
    if (!listo) { llama_log_set(registro, nullptr); ggml_backend_load_all_from_path(texto(e, carpeta).c_str()); llama_backend_init(); listo = true; }
    if (ggml_backend_dev_count() == 0) return e->NewStringUTF("no hay motor para este procesador");
    cierra();
    llama_model_params m = llama_model_default_params(); m.n_gpu_layers = 0;
    modelo = llama_model_load_from_file(texto(e, archivo).c_str(), m);
    if (!modelo) return e->NewStringUTF("no se pudo abrir el modelo");
    llama_context_params c = llama_context_default_params(); c.n_ctx = memoria; c.n_batch = 256; c.n_ubatch = 256; c.n_threads = hilos; c.n_threads_batch = hilos; c.no_perf = true;
    ctx = llama_init_from_model(modelo, c);
    if (!ctx) { cierra(); return e->NewStringUTF("no alcanza la memoria"); }
    return nullptr;
}
extern "C" JNIEXPORT void JNICALL Java_com_moonoslinux_eclipse_Motor_cierra(JNIEnv *, jclass) { cierra(); }
extern "C" JNIEXPORT void JNICALL Java_com_moonoslinux_eclipse_Motor_para(JNIEnv *, jclass) { para = true; }

// Devuelve los números de la respuesta: palabras leídas, segundos leyendo, palabras escritas, segundos escribiendo. null si falló.
extern "C" JNIEXPORT jfloatArray JNICALL Java_com_moonoslinux_eclipse_Motor_escribe(JNIEnv *e, jclass, jstring pedido, jint tope, jobject quien) {
    if (!ctx) return nullptr;
    para = false; jmethodID va = e->GetMethodID(e->GetObjectClass(quien), "va", "([B)V");
    const llama_vocab *v = llama_model_get_vocab(modelo); std::string s = texto(e, pedido);
    std::vector<llama_token> t(s.size() + 16); int n = llama_tokenize(v, s.c_str(), (int) s.size(), t.data(), (int) t.size(), true, true);
    if (n <= 0 || n + 32 > (int) llama_n_ctx(ctx)) return nullptr;
    t.resize(n); tope = std::min<int>(tope, (int) llama_n_ctx(ctx) - n - 1);
    // si la charla sigue, solo se lee lo nuevo; este modelo no permite volver atrás, así que si cambió algo se lee todo otra vez
    size_t igual = 0; while (igual < dentro.size() && igual < t.size() && dentro[igual] == t[igual]) igual++;
    if (igual < dentro.size() || igual >= t.size()) { llama_memory_clear(llama_get_memory(ctx), true); dentro.clear(); igual = 0; }
    int64_t t0 = ggml_time_us(); if (!lee(t, igual)) { if (!para) { llama_memory_clear(llama_get_memory(ctx), true); dentro.clear(); return nullptr; } }
    int64_t t1 = ggml_time_us(); int hechas = 0; std::string junta; char b[256];
    llama_sampler *q = llama_sampler_chain_init(llama_sampler_chain_default_params());
    llama_sampler_chain_add(q, llama_sampler_init_penalties(llama_n_vocab(v) > 0 ? 96 : 0, 1.05f, 0, 0)); llama_sampler_chain_add(q, llama_sampler_init_top_k(20)); llama_sampler_chain_add(q, llama_sampler_init_top_p(.85f, 1));
    llama_sampler_chain_add(q, llama_sampler_init_temp(.3f)); llama_sampler_chain_add(q, llama_sampler_init_dist(LLAMA_DEFAULT_SEED));
    while (!para && hechas < tope) {
        llama_token x = llama_sampler_sample(q, ctx, -1); if (llama_vocab_is_eog(v, x)) break;
        int k = llama_token_to_piece(v, x, b, sizeof b, 0, false); if (k > 0) junta.append(b, k); hechas++;
        size_t z = entero(junta);
        if (z > 0) { jbyteArray a = e->NewByteArray((jsize) z); e->SetByteArrayRegion(a, 0, (jsize) z, (const jbyte *) junta.data()); e->CallVoidMethod(quien, va, a); e->DeleteLocalRef(a); junta.erase(0, z); if (e->ExceptionCheck()) break; }
        std::vector<llama_token> uno{x}; if (!lee(uno, 0)) break;
    }
    llama_sampler_free(q); int64_t t2 = ggml_time_us(); if (e->ExceptionCheck()) return nullptr;
    float r[4] = {(float) (t.size() - igual), (t1 - t0) / 1e6f, (float) hechas, (t2 - t1) / 1e6f}; jfloatArray f = e->NewFloatArray(4); e->SetFloatArrayRegion(f, 0, 4, r); return f;
}
