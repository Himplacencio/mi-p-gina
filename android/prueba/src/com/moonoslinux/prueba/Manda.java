package com.moonoslinux.prueba;

import android.app.*;
import android.content.*;

/** Manda un aviso en el momento que se le pide: am broadcast -n com.moonoslinux.prueba/.Manda --ei importa 4 --es titulo Ana --es texto Hola [--ei id 1]. Con «--ei baja 30» es una descarga que va en ese número. */
public final class Manda extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) {
        int q = i.getIntExtra("importa", 4), id = i.getIntExtra("id", 1), baja = i.getIntExtra("baja", -1); String canal = "importa" + q; NotificationManager m = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE); m.createNotificationChannel(new NotificationChannel(canal, "Importancia " + q, q));
        Notification.Builder n = new Notification.Builder(c, canal).setSmallIcon(android.R.drawable.ic_dialog_email).setContentTitle(i.getStringExtra("titulo")).setContentText(i.getStringExtra("texto")).setAutoCancel(true)
            .setContentIntent(PendingIntent.getActivity(c, 0, new Intent(c, Juego.class).putExtra("normal", true).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_IMMUTABLE)); if (baja >= 0) n.setProgress(100, baja, false); m.notify(id, n.build());
    }
}
