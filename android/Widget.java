package com.spji.cityassistant;
import android.app.*;
import android.appwidget.*;
import android.content.*;
import android.widget.*;
import java.time.*;

public class Widget extends AppWidgetProvider {
    static void refresh(Context c){
        AppWidgetManager mgr=AppWidgetManager.getInstance(c);
        new Widget().onUpdate(c,mgr,mgr.getAppWidgetIds(new ComponentName(c,Widget.class)));
    }
    public void onUpdate(Context c,AppWidgetManager mgr,int[] ids){
        LocalDate today=LocalDate.now(Reminders.ZONE);
        LocalDate d=Reminders.next(c,today);
        for(int id:ids){
            RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.widget);
            String label=d==null?"Ouvrir le calendrier":"Végétaux\nJ−"+(d.toEpochDay()-today.toEpochDay())+" · "+d.format(java.time.format.DateTimeFormatter.ofPattern("dd/MM"));
            v.setTextViewText(R.id.label,"SPJI • 95190\n"+label);
            v.setOnClickPendingIntent(R.id.label,Reminders.open(c));
            mgr.updateAppWidget(id,v);
        }
    }
}
