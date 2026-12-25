package com.moonoslinux.inicio;

import android.content.Context;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.telephony.PhoneStateListener;
import android.telephony.SignalStrength;
import android.telephony.TelephonyManager;

/** La señal del celular y el Wi-Fi, para los íconos de la barra. Solo mira cuánta señal hay: la app no tiene permiso de internet. */
@SuppressWarnings("deprecation") final class Red {
    int barras, wifi = -1; boolean avion, sinChip; private final Context c; private final Runnable cambio; private final TelephonyManager tel; private final ConnectivityManager con; private boolean oye; private int antes = -1;
    private final PhoneStateListener senal = new PhoneStateListener() { @Override public void onSignalStrengthsChanged(SignalStrength s) { barras = s == null ? 0 : s.getLevel(); mira(); } };
    private final ConnectivityManager.NetworkCallback red = new ConnectivityManager.NetworkCallback() {
        @Override public void onCapabilitiesChanged(Network n, NetworkCapabilities k) { if (!k.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) wifi = -1; else { int f = Build.VERSION.SDK_INT >= 29 ? k.getSignalStrength() : -50; wifi = f == Integer.MIN_VALUE || f >= -60 ? 3 : f >= -72 ? 2 : 1; } mira(); }
        @Override public void onLost(Network n) { wifi = -1; mira(); }
    };
    Red(Context c, Runnable cambio) { this.c = c; this.cambio = cambio; tel = (TelephonyManager) c.getSystemService(Context.TELEPHONY_SERVICE); con = (ConnectivityManager) c.getSystemService(Context.CONNECTIVITY_SERVICE); }
    void empieza() { if (oye) return; oye = true; try { tel.listen(senal, PhoneStateListener.LISTEN_SIGNAL_STRENGTHS); } catch (RuntimeException e) { /* tablet sin teléfono */ } try { con.registerDefaultNetworkCallback(red, new Handler(Looper.getMainLooper())); } catch (RuntimeException e) { /* sin dato de red: no se dibuja el Wi-Fi */ } mira(); }
    void termina() { if (!oye) return; oye = false; try { tel.listen(senal, PhoneStateListener.LISTEN_NONE); } catch (RuntimeException e) { /* tablet sin teléfono */ } try { con.unregisterNetworkCallback(red); } catch (RuntimeException e) { /* ya estaba suelto */ } }
    void mira() { avion = Settings.Global.getInt(c.getContentResolver(), Settings.Global.AIRPLANE_MODE_ON, 0) != 0; int s = tel == null ? TelephonyManager.SIM_STATE_ABSENT : tel.getSimState(); sinChip = s == TelephonyManager.SIM_STATE_ABSENT || s == TelephonyManager.SIM_STATE_UNKNOWN; int n = barras * 100 + (wifi + 1) * 10 + (avion ? 2 : 0) + (sinChip ? 1 : 0); if (n != antes) { antes = n; cambio.run(); } }          // el celular avisa a cada rato, aunque nada cambie
}
