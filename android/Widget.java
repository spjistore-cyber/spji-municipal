package com.spji.cityassistant;

import android.appwidget.*;
import android.content.*;
import android.graphics.*;
import android.widget.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
import org.json.*;

public class Widget extends AppWidgetProvider {
    static final String[] LABELS={"Ordures","Tri","Végétaux","Encombrants"};
    static void refresh(Context c){
        AppWidgetManager mgr=AppWidgetManager.getInstance(c);
        new Widget().onUpdate(c,mgr,mgr.getAppWidgetIds(new ComponentName(c,Widget.class)));
    }
    static Bitmap meter(long days,int color,String title,String detail,String note){
        Bitmap b=Bitmap.createBitmap(640,190,Bitmap.Config.ARGB_8888);
        Canvas c=new Canvas(b);
        Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setColor(0xff174b40);c.drawRoundRect(0,4,640,186,26,26,p);
        p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(12);
        p.setColor(0xff41665e);c.drawCircle(92,95,70,p);
        p.setColor(color);p.setStrokeCap(Paint.Cap.ROUND);
        if(days>=0)c.drawArc(22,25,162,165,-90,Math.max(28,360-days*19),false,p);
        p.setStyle(Paint.Style.FILL);p.setTextAlign(Paint.Align.CENTER);
        p.setTypeface(Typeface.DEFAULT_BOLD);p.setColor(Color.WHITE);p.setTextSize(37);
        c.drawText(days<0?"—":days==0?"Jour J":"J−"+days,92,107,p);
        p.setTextAlign(Paint.Align.LEFT);p.setTextSize(26);p.setColor(0xff91dfbd);
        c.drawText(title,190,50,p);p.setTextSize(34);p.setColor(Color.WHITE);
        c.drawText(detail,190,99,p);p.setTextSize(25);p.setTypeface(Typeface.DEFAULT);
        c.drawText(note,190,146,p);
        return b;
    }
    public void onUpdate(Context c,AppWidgetManager mgr,int[] ids){
        if(ids.length==0)return;
        LocalDate today=LocalDate.now(Reminders.ZONE), next=null;
        int kind=0, color=Color.GRAY;
        SharedPreferences prefs=c.getSharedPreferences("prefs",0);
        try{
            JSONArray groups=new JSONArray(prefs.getString("groups","[]"));
            JSONArray palette=new JSONArray(prefs.getString("palette","[]"));
            for(int i=0;i<4;i++){
                JSONArray dates=groups.getJSONArray(i);
                for(int j=0;j<dates.length();j++){
                    LocalDate day=LocalDate.parse(dates.getString(j));
                    if(day.isBefore(today))continue;
                    if(next==null||day.isBefore(next)){
                        next=day; kind=i; color=Color.parseColor(palette.getString(i));
                    }
                    break;
                }
            }
        }catch(JSONException ignored){}
        for(int id:ids){
            RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.widget);
            String label="SPJI · Ouvrir le calendrier";
            if(next!=null){
                long n=next.toEpochDay()-today.toEpochDay();
                label=LABELS[kind]+" · "+next.format(DateTimeFormatter.ofPattern("dd/MM"))+(kind==2?"":"\nEstimation");
                v.setImageViewBitmap(R.id.counter,meter(n,color,"COLLECTE",LABELS[kind],next.format(DateTimeFormatter.ofPattern("dd/MM"))+(kind==2?"":" · Estimation")));
                v.setContentDescription(R.id.counter,n==0?"Aujourd’hui":"Dans "+n+" jours");
            }else v.setImageViewResource(R.id.counter,R.drawable.spji);
            boolean special="specific".equals(prefs.getString("mode",""));
            int day=today.getDayOfMonth();
            int left=(day<=15?15:today.lengthOfMonth())-day;
            int minutes=LocalTime.now(Reminders.ZONE).toSecondOfDay()/60;
            boolean changing=left==0&&minutes>=1230&&minutes<1260;
            boolean after=left==0&&minutes>=1260;
            boolean odd=(day<=15)!=after;
            if(after)left=day==15?today.lengthOfMonth()-15:15;
            String side=special?"Règle particulière":changing?"Changement en cours":odd?"Impair · 1, 3, 5":"Pair · 2, 4, 6";
            v.setImageViewBitmap(R.id.parktime,meter(special?-1:left,0xff85e4be,"PARKING · GOUSSAINVILLE",side,special?"Voir la zone dans SPJI":(odd?"Impair → pair":"Pair → impair")+" · Sauf exception"));
            v.setContentDescription(R.id.parktime,side);
            v.setOnClickPendingIntent(R.id.panel,Reminders.open(c));
            mgr.updateAppWidget(id,v);
        }
    }
}
