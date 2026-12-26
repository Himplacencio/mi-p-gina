package com.moonoslinux.eclipse;

import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import org.json.*;

/** «Mi API»: un servicio de internet con el formato de OpenAI y la llave de cada persona. La llave solo se manda a ese servicio. */
final class Api {
    static final String[][] SERVICIOS = {{"Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai", "gemini-2.5-flash"}, {"Groq", "https://api.groq.com/openai/v1", "llama-3.3-70b-versatile"}, {"OpenRouter", "https://openrouter.ai/api/v1", "qwen/qwen3-32b"}, {"OpenAI", "https://api.openai.com/v1", "gpt-5-mini"}};
    interface Va { void pedazo(String s); }
    private volatile HttpURLConnection con; private volatile boolean para;
    static boolean sirve(String url) { return url.matches("https://[^/\\s]+.*") || url.matches("http://127\\.0\\.0\\.1(:\\d+)?(/.*)?"); }
    void para() { para = true; HttpURLConnection c = con; if (c != null) new Thread(c::disconnect).start(); }
    /** null si salió bien; si no, qué pasó, en palabras. */
    String pregunta(String url, String modelo, String llave, JSONArray charla, Va va) {
        try {
            JSONObject d = new JSONObject().put("model", modelo).put("messages", charla).put("stream", true); d.put(url.contains("api.openai.com") ? "max_completion_tokens" : "max_tokens", 2048);
            HttpURLConnection c = con = (HttpURLConnection) new URL(url.replaceAll("/+$", "") + "/chat/completions").openConnection(); c.setInstanceFollowRedirects(false); c.setRequestMethod("POST"); c.setConnectTimeout(15000); c.setReadTimeout(90000); c.setDoOutput(true); c.setRequestProperty("Content-Type", "application/json"); c.setRequestProperty("Accept", "text/event-stream"); c.setRequestProperty("User-Agent", "MoonOS");
            if (!llave.isEmpty()) c.setRequestProperty("Authorization", "Bearer " + llave);
            try (OutputStream o = c.getOutputStream()) { o.write(d.toString().getBytes(StandardCharsets.UTF_8)); } if (para) return null;
            int q = c.getResponseCode(); if (q != 200) return q == 401 || q == 403 ? "La llave no funciona. Revísala en Ajustes." : q == 429 ? "El servicio llegó a su límite por ahora. Prueba más tarde." : q == 404 || q == 400 ? "El servicio no conoce ese modelo o esa dirección (" + q + "). Revísalos en Ajustes." : "El servicio falló (" + q + "). Prueba más tarde.";
            boolean algo = false; try (BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8))) {
                String l; while (!para && (l = r.readLine()) != null) { if (!l.startsWith("data:")) continue; l = l.substring(5).trim(); if (l.equals("[DONE]")) break; JSONArray a; try { a = new JSONObject(l).optJSONArray("choices"); } catch (JSONException e) { continue; } JSONObject x = a == null || a.length() == 0 ? null : a.getJSONObject(0).optJSONObject("delta"); if (x != null && !x.isNull("content")) { String s = x.optString("content"); if (!s.isEmpty()) { algo = true; va.pedazo(s); } } } }
            return algo || para ? null : "El servicio contestó vacío. Prueba con otro modelo.";
        } catch (IOException | JSONException | RuntimeException e) { return para ? null : e instanceof java.net.UnknownHostException || e instanceof java.net.ConnectException ? "No hay conexión con el servicio. Revisa tu internet." : e instanceof java.net.SocketTimeoutException ? "El servicio no contestó a tiempo." : "Se cortó la conexión con el servicio."; }
        finally { HttpURLConnection c = con; if (c != null) c.disconnect(); con = null; }
    }
}
