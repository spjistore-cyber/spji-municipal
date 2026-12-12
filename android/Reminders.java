package com.spji.cityassistant;
import android.app.*;
import android.content.*;
import java.time.*;
import org.json.*;

public class Reminders extends BroadcastReceiver {
    static final ZoneId ZONE=ZoneId.of("Europe/Paris");
    static LocalDate next(Context c,LocalDate from){
        try{
            JSONArray a=new JSONArray(c.getSharedPreferences("prefs",0).getString("dates","[]"));
            for(int i=0;i<a.length();i++){
                LocalDate d=LocalDate.parse(a.getString(i));
                if(!d.isBefore(from))return d;
            }
        }catch(Exception ignored){}
        return null;
    }
    static PendingIntent open(Context c){
        return PendingIntent.getActivity(c,0,new Intent(c,Main.class),PendingIntent.FLAG_IMMUTABLE);
    }
    static void plan(Context c){
        AlarmManager mgr=c.getSystemService(AlarmManager.class);
        PendingIntent alarm=PendingIntent.getBroadcast(c,1,new Intent(c,Reminders.class).setAction("com.spji.GREEN"),PendingIntent.FLAG_IMMUTABLE);
        mgr.cancel(alarm);
        if(!c.getSharedPreferences("prefs",0).getBoolean("enabled",false))return;
        ZonedDateTime now=ZonedDateTime.now(ZONE);
        LocalDate d=next(c,now.toLocalDate().plusDays(now.getHour()<19?1:2));
        if(d!=null)mgr.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,d.minusDays(1).atTime(19,0).atZone(ZONE).toInstant().toEpochMilli(),alarm);
    }
    public void onReceive(Context c,Intent intent){
        SharedPreferences p=c.getSharedPreferences("prefs",0);
        ZonedDateTime now=ZonedDateTime.now(ZONE);
        LocalDate d=now.toLocalDate().plusDays(1);
        if("com.spji.GREEN".equals(intent.getAction())&&now.getHour()>=19&&p.getBoolean("enabled",false)
           &&d.equals(next(c,d))&&!d.toString().equals(p.getString("last",""))){
            NotificationManager m=c.getSystemService(NotificationManager.class);
            m.createNotificationChannel(new NotificationChannel("green","Végétaux",3));
            if(m.areNotificationsEnabled()){
                m.notify(3,new Notification.Builder(c,"green").setSmallIcon(android.R.drawable.ic_popup_reminder)
                  .setColor(android.graphics.Color.parseColor(p.getString("color","#236dd2")))
                  .setContentTitle("Végétaux · "+d).setContentText("Sortez le bac ce soir à Goussainville.")
                  .setContentIntent(open(c)).setAutoCancel(true).build());
                p.edit().putString("last",d.toString()).apply();
            }
        }
        plan(c); Widget.refresh(c);
    }
}
