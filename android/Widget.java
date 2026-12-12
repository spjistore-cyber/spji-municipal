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
    static Bitmap ring(long days,int color){
        Bitmap b=Bitmap.createBitmap(220,150,Bitmap.Config.ARGB_8888);
        Canvas canvas=new Canvas(b);
        Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setColor(Color.WHITE);
        canvas.drawCircle(80,75,73,p);
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeWidth(12);
        p.setColor(color);
        canvas.drawArc(16,11,144,139,-90,Math.max(32,360-days*10),false,p);
        p.setStyle(Paint.Style.FILL);
        p.setColor(0xff173847);
        p.setTextAlign(Paint.Align.CENTER);
        p.setTextSize(34);
        p.setFakeBoldText(true);
        canvas.drawText(days==0?"Jour J":"J−"+days,80,87,p);
        p.setColor(0xffdae5e4);
        canvas.drawRoundRect(165,53,211,113,6,6,p);
        p.setColor(0xff889a9d);
        canvas.drawRect(199,53,211,110,p);
        p.setColor(color);
        canvas.drawRoundRect(160,42,216,57,4,4,p);
        p.setColor(Color.BLACK);
        canvas.drawCircle(200,114,7,p);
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
                v.setImageViewBitmap(R.id.counter,ring(n,color));
                v.setContentDescription(R.id.counter,n==0?"Aujourd’hui":"Dans "+n+" jours");
            }else v.setImageViewResource(R.id.counter,R.drawable.spji);
            v.setTextViewText(R.id.label,label);
            v.setOnClickPendingIntent(R.id.panel,Reminders.open(c));
            mgr.updateAppWidget(id,v);
        }
    }
}
