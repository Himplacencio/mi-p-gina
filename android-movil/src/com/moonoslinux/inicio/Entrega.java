package com.moonoslinux.inicio;

import android.content.*;
import android.database.*;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import android.webkit.MimeTypeMap;
import java.io.*;
import java.util.Locale;

/** Le presta a otra app un solo archivo, solo para leer y solo cuando la persona elige abrirlo o compartirlo. Nada de afuera de la carpeta de MoonOS sale por aquí. */
public final class Entrega extends ContentProvider {
    static File base(Context c) { File f = c.getExternalFilesDir(null); return f != null ? f : new File(c.getFilesDir(), "archivos"); }
    static Uri de(Context c, File f) throws IOException { String b = base(c).getCanonicalPath(), p = f.getCanonicalPath(); if (!p.startsWith(b + "/")) throw new IOException("fuera de la carpeta"); return new Uri.Builder().scheme("content").authority(c.getPackageName() + ".entrega").path(p.substring(b.length() + 1)).build(); }
    private File archivo(Uri u) throws FileNotFoundException { try { String b = base(getContext()).getCanonicalPath(); File f = new File(b, String.valueOf(u.getPath())).getCanonicalFile(); if (!f.getPath().startsWith(b + "/") || !f.isFile()) throw new FileNotFoundException("no está"); return f; } catch (FileNotFoundException e) { throw e; } catch (IOException e) { throw new FileNotFoundException("no está"); } }
    static String tipo(String n) { int p = n.lastIndexOf('.'); String t = p < 0 ? null : MimeTypeMap.getSingleton().getMimeTypeFromExtension(n.substring(p + 1).toLowerCase(Locale.ROOT)); return t == null ? "application/octet-stream" : t; }
    @Override public boolean onCreate() { return true; }
    @Override public String getType(Uri u) { return tipo(String.valueOf(u.getLastPathSegment())); }
    @Override public ParcelFileDescriptor openFile(Uri u, String modo) throws FileNotFoundException { if (!"r".equals(modo)) throw new SecurityException("solo se puede leer"); return ParcelFileDescriptor.open(archivo(u), ParcelFileDescriptor.MODE_READ_ONLY); }
    @Override public Cursor query(Uri u, String[] col, String s, String[] a, String o) { File f; try { f = archivo(u); } catch (FileNotFoundException e) { return null; } String[] c = col == null ? new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE} : col; MatrixCursor m = new MatrixCursor(c, 1); Object[] v = new Object[c.length]; for (int i = 0; i < c.length; i++) v[i] = OpenableColumns.DISPLAY_NAME.equals(c[i]) ? f.getName() : OpenableColumns.SIZE.equals(c[i]) ? (Object) f.length() : null; m.addRow(v); return m; }
    @Override public Uri insert(Uri u, ContentValues v) { throw new UnsupportedOperationException(); }
    @Override public int delete(Uri u, String s, String[] a) { throw new UnsupportedOperationException(); }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { throw new UnsupportedOperationException(); }
}
