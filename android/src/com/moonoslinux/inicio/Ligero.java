package com.moonoslinux.inicio;

import android.app.ActivityManager;
import android.app.usage.StorageStatsManager;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.graphics.*;
import android.os.Environment;
import android.os.StatFs;
import android.os.storage.StorageManager;
import android.text.TextPaint;
import android.text.TextUtils;
import android.text.format.Formatter;
import android.view.*;
import java.io.File;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Locale;

/**
 * «Aligerar el celular»: las apps que más ocupan, para quitar las que no se usan. No pide permisos ni borra nada por su cuenta: el último paso
 * siempre lo confirma Android. A propósito no «libera memoria» cerrando apps: Android las vuelve a abrir y gasta más.
 */
final class Ligero extends Capa {
    private static final class Fila { String titulo, nota, tam, corto; Apps.App a; long b; boolean trae; float y, al; }
    private ArrayList<Fila> filas = new ArrayList<>(); private String espacio = "", memoria = ""; private float usado, y0, x0, ay, tira, yLista; private int vuelta, modo, en = -1; private VelocityTracker vel; private final RectF hoja = new RectF(); private final Path corte = new Path(); private final Desliza lista = new Desliza(this::invalidate);
    private final Paint tit = U.texto(21, U.semi, -1), sub = U.texto(13, U.normal, 0x99FFFFFF), sec = U.texto(14, U.semi, -1), nota = U.texto(12.5f, U.normal, 0x8CFFFFFF), nom = U.texto(15, U.media, -1), bot = U.texto(13, U.semi, -1);
    Ligero(Inicio in) { super(in, 170, .92f); }

    @Override void abre() { super.abre(); lee(); }
    @Override void alCerrar() { filas = new ArrayList<>(); lista.para(); lista.x = 0; tira = 0; vuelta++; }
    private static long pesa(String s) { return s == null ? 0 : new File(s).length(); }

    /** Se mide al abrir y cada vez que se instala o se quita algo. */
    void lee() {
        if (!abierta) return; final int esta = ++vuelta; final ArrayList<Apps.App> l = new ArrayList<>(in.apps.todas);
        new Thread(() -> {
            PackageManager pm = in.getPackageManager(); HashSet<String> ya = new HashSet<>(); ArrayList<Fila> tuyas = new ArrayList<>(), suyas = new ArrayList<>();
            for (Apps.App a : l) {
                String q = a.comp.getPackageName(); if (!ya.add(q)) continue;
                try { ApplicationInfo i = pm.getApplicationInfo(q, 0); Fila f = new Fila(); f.a = a; f.b = pesa(i.sourceDir); if (i.splitSourceDirs != null) for (String s : i.splitSourceDirs) f.b += pesa(s); f.trae = (i.flags & ApplicationInfo.FLAG_SYSTEM) != 0; f.tam = Formatter.formatShortFileSize(in, f.b); (f.trae ? suyas : tuyas).add(f); } catch (PackageManager.NameNotFoundException e) { /* se acaba de quitar */ }
            }
            final ArrayList<Fila> n = new ArrayList<>(); n.add(titulo("Las que instalaste", tuyas.isEmpty() ? "Todavía no hay ninguna." : "Sin contar sus datos. Quita las que no uses.")); tuyas.sort((a, b) -> Long.compare(b.b, a.b)); n.addAll(tuyas);
            n.add(titulo("Las que venían en el celular", "Ábrela y toca «Inhabilitar», si tu celular deja. Si no la conoces, déjala.")); suyas.sort((a, b) -> Long.compare(b.b, a.b)); n.addAll(suyas);
            float y = 0; for (Fila f : n) { f.y = y; f.al = U.dp(f.titulo != null ? 64 : 62); y += f.al; } final float alto = y;
            long tot, lib; try { StorageStatsManager m = in.getSystemService(StorageStatsManager.class); tot = m.getTotalBytes(StorageManager.UUID_DEFAULT); lib = m.getFreeBytes(StorageManager.UUID_DEFAULT); } catch (Exception e) { StatFs s = new StatFs(Environment.getDataDirectory().getPath()); tot = s.getTotalBytes(); lib = s.getAvailableBytes(); }
            final String es = "Espacio libre: " + Formatter.formatShortFileSize(in, lib) + " de " + Formatter.formatShortFileSize(in, tot); final float us = tot > 0 ? 1 - lib / (float) tot : 0;
            ActivityManager.MemoryInfo r = new ActivityManager.MemoryInfo(); in.getSystemService(ActivityManager.class).getMemoryInfo(r); final String me = String.format(new Locale("es"), "Memoria en uso: %.1f de %.1f GB", (r.totalMem - r.availMem) / 1073741824.0, r.totalMem / 1073741824.0);
            post(() -> { if (esta != vuelta || !abierta) return; filas = n; espacio = es; memoria = me; usado = us; altoLista = alto; mide(); lista.x = Math.min(lista.x, lista.max); invalidate(); });
        }, "aligerar").start();
    }
    private float altoLista;
    private static Fila titulo(String s, String d) { Fila f = new Fila(); f.titulo = s; f.nota = d; return f; }

    private void mide() { float W = getWidth(), H = getHeight(), an = Math.min(W, U.dp(520)); hoja.set((W - an) / 2, in.arriba + U.dp(44), (W + an) / 2, H + U.dp(60)); yLista = hoja.top + U.dp(134); lista.max = Math.max(0, altoLista + in.abajo + U.dp(18) - (H - yLista)); }
    private RectF boton(Fila f, float y) { float an = U.dp(f.trae ? 62 : 80), m = y + f.al / 2; return new RectF(hoja.right - U.dp(20) - an, m - U.dp(16), hoja.right - U.dp(20), m + U.dp(16)); }

    @Override protected void onDraw(Canvas c) {
        mide(); float x = ap.x, H = getHeight(), d = (1 - x) * (H - hoja.top) + tira; c.save(); c.translate(0, d); t.set(hoja); c.save(); c.translate(0, -d); t.offset(0, d); in.fondo.vidrio(c, t, U.dp(32), 0xE0121119, 1); c.restore();
        p.setColor(0x44FFFFFF); t.set(hoja.centerX() - U.dp(20), hoja.top + U.dp(10), hoja.centerX() + U.dp(20), hoja.top + U.dp(14)); c.drawRoundRect(t, U.dp(2), U.dp(2), p);
        float l = hoja.left + U.dp(24), r = hoja.right - U.dp(24); c.drawText("Aligerar el celular", l, hoja.top + U.dp(48), tit); c.drawText(filas.isEmpty() ? "Midiendo tus apps…" : memoria, l, hoja.top + U.dp(70), sub);
        t.set(l, hoja.top + U.dp(86), r, hoja.top + U.dp(94)); p.setColor(0x22FFFFFF); c.drawRoundRect(t, U.dp(4), U.dp(4), p); if (usado > 0) { t.right = l + Math.max(U.dp(8), (r - l) * usado * U.suave(.3f, 1, x)); p.setColor(usado > .9f ? U.ROJO : U.LILA); c.drawRoundRect(t, U.dp(4), U.dp(4), p); } c.drawText(espacio, l, hoja.top + U.dp(116), sub);
        c.clipRect(hoja.left, yLista, hoja.right, H - d); int i = 0;
        for (Fila f : filas) {
            float y = yLista + f.y - lista.x, m = y + f.al / 2; if (y > H || y + f.al < yLista) { i++; continue; } float v = U.suave(.2f + Math.min(i, 9) * .05f, .7f + Math.min(i, 9) * .03f, x);
            if (f.titulo != null) { sec.setColor(U.alfa(-1, v)); nota.setColor(U.alfa(0x8CFFFFFF, v)); c.drawText(f.titulo, l, y + U.dp(30), sec); c.drawText(TextUtils.ellipsize(f.nota, new TextPaint(nota), r - l, TextUtils.TruncateAt.END).toString(), l, y + U.dp(48), nota); i++; continue; }
            if (i == en) { p.setColor(0x16FFFFFF); t.set(hoja.left + U.dp(10), y, hoja.right - U.dp(10), y + f.al); c.drawRoundRect(t, U.dp(18), U.dp(18), p); }
            if (f.a.color != null) { p.setColor(-1); p.setAlpha((int) (255 * v)); t.set(l - U.dp(2), m - U.dp(22), l + U.dp(42), m + U.dp(22)); c.drawBitmap(f.a.color, null, t, p); }
            RectF b = boton(f, y); if (f.corto == null) f.corto = TextUtils.ellipsize(f.a.nombre, new TextPaint(nom), b.left - l - U.dp(64), TextUtils.TruncateAt.END).toString(); nom.setColor(U.alfa(-1, v)); nota.setColor(U.alfa(0x8CFFFFFF, v)); c.drawText(f.corto, l + U.dp(54), m - U.dp(2), nom); c.drawText(f.tam, l + U.dp(54), m + U.dp(16), nota);
            p.setColor(U.alfa(f.trae ? 0x22FFFFFF : 0x33FF6B7D, v)); c.drawRoundRect(b, U.dp(16), U.dp(16), p); bot.setColor(U.alfa(f.trae ? -1 : 0xFFFF9AA6, v)); bot.setTextAlign(Paint.Align.CENTER); c.drawText(f.trae ? "Ver" : "Quitar", b.centerX(), m + U.dp(4.6f), bot); i++;
        }
        c.restore();
    }
    private int cual(float y) { if (y < yLista) return -1; float q = y - yLista + lista.x; for (int i = 0; i < filas.size(); i++) { Fila f = filas.get(i); if (f.titulo == null && q >= f.y && q < f.y + f.al) return i; } return -1; }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) { fin(); return false; } if (y < hoja.top) { cierra(); return true; } boolean corria = Math.abs(lista.v) > U.dp(60); lista.para(); x0 = x; y0 = ay = y; modo = corria ? 2 : 0; en = corria ? -1 : cual(y); invalidate(); return true;
            case MotionEvent.ACTION_MOVE: if (!abierta) return true; if (modo == 0 && Math.abs(y - y0) > U.dp(9)) { en = -1; modo = y > y0 && (lista.x <= 0 || y0 < yLista) ? 1 : 2; ay = y0 = y0 + U.dp(y > y0 ? 9 : -9); } if (modo == 1) { tira = Math.max(0, y - y0); invalidate(); } else if (modo == 2) { lista.mueve(ay - y); ay = y; } return true;
            case MotionEvent.ACTION_UP: vel.computeCurrentVelocity(1000); float vy = vel.getYVelocity();
                if (modo == 1 && abierta) { if (tira > U.dp(110) || vy > U.dp(700)) cierra(); else vuelve(); } else if (modo == 2) lista.suelta(-vy);
                else if (abierta && en >= 0 && en == cual(y) && en < filas.size()) { Fila f = filas.get(en); performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); if (!f.trae && x > boton(f, yLista + f.y - lista.x).left - U.dp(8)) in.apps.desinstala(f.a); else in.apps.info(f.a); } en = -1; fin(); invalidate(); return true;
            case MotionEvent.ACTION_CANCEL: en = -1; if (modo == 1) vuelve(); if (modo == 2) lista.suelta(0); fin(); invalidate(); return true;
        }
        return true;
    }
    private void vuelve() { new Resorte(tira, 260, .95f, v -> { tira = v; invalidate(); }).a(0); }
    private void fin() { if (vel != null) { vel.recycle(); vel = null; } }
    /** Para la prueba: cuántas apps muestra y dónde está el primer botón de «Quitar». */
    String estado() { String b = "0,0"; int n = 0; for (Fila f : filas) if (f.titulo == null) { n++; if (!f.trae && b.equals("0,0")) { RectF q = boton(f, yLista + f.y - lista.x); b = Math.round(q.centerX()) + "," + Math.round(q.centerY()); } } return " ligero=" + (abierta ? 1 : 0) + " cuantas=" + n + " quitar=" + b; }
}
