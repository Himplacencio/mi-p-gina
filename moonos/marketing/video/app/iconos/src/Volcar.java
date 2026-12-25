package com.moonoslinux.iconos;

import android.app.Activity;
import android.content.Intent;
import android.content.pm.*;
import android.content.res.Configuration;
import android.content.res.Resources;
import android.graphics.*;
import android.graphics.drawable.*;
import android.os.Bundle;
import android.util.DisplayMetrics;
import android.util.Log;
import java.io.*;
import java.util.Locale;

/** Solo para el video: guarda el ícono (fondo y dibujo, por separado y en grande) y el nombre en español de las apps que trae el celular virtual. No se publica. */
public final class Volcar extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        new Thread(() -> {
            File d = getFilesDir(); PackageManager pm = getPackageManager(); StringBuilder t = new StringBuilder(); int i = 0;
            Configuration es = new Configuration(getResources().getConfiguration()); es.setLocale(new Locale("es", "US")); es.densityDpi = DisplayMetrics.DENSITY_XXXHIGH;
            for (ResolveInfo r : pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0)) try {
                ActivityInfo a = r.activityInfo; if (a.packageName.equals(getPackageName())) continue; Resources q = pm.getResourcesForApplication(a.applicationInfo, es);
                int l = a.labelRes != 0 ? a.labelRes : a.applicationInfo.labelRes; String n = l != 0 ? q.getString(l) : String.valueOf(r.loadLabel(pm)); Drawable o = q.getDrawableForDensity(a.getIconResource(), DisplayMetrics.DENSITY_XXXHIGH, null); String k = String.format(Locale.ROOT, "%02d", i++);
                if (o instanceof AdaptiveIconDrawable) { guarda(((AdaptiveIconDrawable) o).getBackground(), 864, new File(d, k + "-fondo.png")); guarda(((AdaptiveIconDrawable) o).getForeground(), 864, new File(d, k + "-dibujo.png")); } else guarda(o, 576, new File(d, k + "-entero.png"));
                t.append(k).append('\t').append(a.packageName).append('\t').append(a.name).append('\t').append(n).append('\n');
            } catch (Exception e) { Log.w("Volcar", r.activityInfo.packageName, e); }
            try (Writer w = new OutputStreamWriter(new FileOutputStream(new File(d, "lista.tsv")), "UTF-8")) { w.write(t.toString()); } catch (IOException e) { Log.e("Volcar", "lista", e); }
            Log.i("Volcar", "listo " + i);
        }).start();
    }
    private static void guarda(Drawable o, int l, File f) throws IOException { if (o == null) return; Bitmap b = Bitmap.createBitmap(l, l, Bitmap.Config.ARGB_8888); o.setBounds(0, 0, l, l); o.draw(new Canvas(b)); try (OutputStream s = new FileOutputStream(f)) { b.compress(Bitmap.CompressFormat.PNG, 100, s); } }
}
