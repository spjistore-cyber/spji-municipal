package com.spji.cityassistant;

import android.app.job.*;
import android.content.*;
import android.util.*;
import java.io.*;
import java.time.*;
import java.util.*;
import java.security.*;
import org.json.*;

public final class SyncJob extends JobService {
    static final int ID=419;
    private volatile boolean stopped;
    static void register(Context c){
        JobScheduler js=c.getSystemService(JobScheduler.class);
        if(js.getPendingJob(ID)==null)js.schedule(new JobInfo.Builder(ID,new ComponentName(c,SyncJob.class))
            .setPersisted(true).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
            .setPeriodic(21600000L,3600000L).build());
    }
    static AtomicFile cache(Context c){return new AtomicFile(new File(c.getFilesDir(),"verified-city.json"));}
    static synchronized String cached(Context c){
        try{return new String(cache(c).readFully(),"UTF-8");}catch(IOException e){return null;}
    }
    static void require(boolean valid)throws IOException{if(!valid)throw new IOException("invalid calendar");}
    static void validate(JSONObject d)throws Exception{
        JSONArray rows=d.getJSONArray("addresses");
        int year=LocalDate.parse(d.getString("validUntil")).getYear();
        require(d.getInt("schema")==2&&"95280".equals(d.getString("code"))&&rows.length()>6000&&rows.length()<15000);
        require(year>=2027&&year<=LocalDate.now(Reminders.ZONE).getYear()+1&&d.getString("validUntil").equals(year+"-12-31"));
        require(!OffsetDateTime.parse(d.getString("generated")).toInstant().isAfter(Instant.now().plusSeconds(300)));
        JSONArray sources=d.getJSONArray("sources");
        require(sources.length()==year-2025&&sources.getString(0).equals(Main.LINKS[2])&&sources.getString(1).equals(Main.LINKS[3]));
        for(int i=2;i<sources.length();i++)require(sources.getString(i).matches("https://www[.]calameo[.]com/read/005578286[a-f0-9]{12}"));
        HashSet<String> seen=new HashSet<>();
        for(int i=0;i<rows.length();i++){
            JSONArray row=rows.getJSONArray(i);
            int a=row.getInt(1),b=row.getInt(2),k=row.getInt(3);
            require(row.length()==6&&seen.add(row.getString(0))&&a>=-1&&a<=5&&((b>=-1&&b<=1)||b==6)&&k>=-1&&k<=2
                &&row.getDouble(4)>2.38&&row.getDouble(4)<2.56&&row.getDouble(5)>48.95&&row.getDouble(5)<49.11);
        }
        JSONArray g=d.getJSONArray("green");
        LocalDate prev=LocalDate.of(2025,12,31);
        Set<YearMonth> months=new HashSet<>();
        for(int i=0;i<g.length();i++){
            LocalDate day=LocalDate.parse(g.getString(i));
            require(day.isAfter(prev)&&day.getYear()<=year&&day.getDayOfWeek()==DayOfWeek.THURSDAY);
            prev=day;months.add(YearMonth.from(day));
        }
        require(months.size()==12*(year-2025)&&g.length()>=25*(year-2025)&&g.length()<=45*(year-2025));
        String[] masks={"1","3","5","14","14","135","2"};
        JSONArray weeks=d.getJSONArray("weekly");
        require(weeks.length()==7&&d.getJSONArray("bulky").length()==3);
        for(int i=0;i<7;i++){
            int n=0;JSONArray days=weeks.getJSONArray(i);
            for(LocalDate day=LocalDate.of(2026,1,1);day.getYear()<=year;day=day.plusDays(1))
                if(masks[i].contains(""+day.getDayOfWeek().getValue()))require(days.getString(n++).equals(day.toString()));
            require(days.length()==n);
        }
    }
    static synchronized String fetch(Context c)throws Exception{
        SharedPreferences p=c.getSharedPreferences("prefs",0);
        for(String origin:new String[]{Main.BASE,Main.FALLBACK})try{
            String expected=Main.read(origin+"95280.sha256",128).trim();
            String raw=Main.read(origin+"95280.json"+(origin.equals(Main.BASE)?"":".gz"),1600000);
            byte[] bytes=raw.getBytes("UTF-8"),hash=MessageDigest.getInstance("SHA-256").digest(bytes);
            require(expected.equals(String.format("%064x",new java.math.BigInteger(1,hash))));
            JSONObject d=new JSONObject(raw);validate(d);
            Instant stamp=OffsetDateTime.parse(d.getString("generated")).toInstant();
            if(!stamp.isAfter(Instant.ofEpochMilli(p.getLong("revision",0))))return null;
            require(d.getString("validUntil").compareTo(p.getString("until","2027-12-31"))>=0);
            AtomicFile store=cache(c);FileOutputStream stream=store.startWrite();
            try{stream.write(bytes);store.finishWrite(stream);}catch(IOException e){store.failWrite(stream);throw e;}
            String key=p.getString("home","");
            JSONArray groups=new JSONArray(),rows=d.getJSONArray("addresses");
            for(int i=0;i<4;i++)groups.put(new JSONArray());
            groups.put(2,d.getJSONArray("green"));
            for(int i=0;i<rows.length();i++){
                JSONArray row=rows.getJSONArray(i);
                if(!row.getString(0).equals(key))continue;
                for(int j=1;j<=3;j++)if(row.getInt(j)>=0)groups.put(j==3?3:j-1,d.getJSONArray(j==3?"bulky":"weekly").getJSONArray(row.getInt(j)));
                break;
            }
            p.edit().putString("dates",d.getJSONArray("green").toString()).putString("groups",groups.toString())
                .putLong("revision",stamp.toEpochMilli()).putString("until",d.getString("validUntil")).commit();
            Reminders.plan(c);Widget.refresh(c);return raw;
        }catch(Exception e){Log.w("SPJI-Sync","Source unavailable: "+e.getClass().getSimpleName());}
        throw new IOException("No validated feed");
    }
    public boolean onStartJob(JobParameters args){
        stopped=false;
        new Thread(()->{
            boolean retry=false;
            try{
                String data=fetch(this);
                Log.i("SPJI-Sync",data==null?"validated, no newer version":"updated cache, reminders and widget");
                getSharedPreferences("prefs",0).edit().putLong("checked",System.currentTimeMillis()).commit();
            }catch(Exception e){retry=true;Log.w("SPJI-Sync","Offline; keeping cache");}
            if(!stopped)jobFinished(args,retry);
        }).start();
        return true;
    }
    public boolean onStopJob(JobParameters args){stopped=true;return true;}
}
