package com.spji.cityassistant;

import android.app.*;
import android.os.*;
import android.webkit.*;
import android.content.*;
import android.net.Uri;
import java.io.*;
import java.net.*;
import java.security.*;
import org.json.*;
import java.nio.file.*;

public class Main extends Activity {
    WebView view;
    static final String BASE="https://spjistore-cyber.github.io/spji-municipal/";
    static final String FALLBACK="https://raw.githubusercontent.com/spjistore-cyber/spji-municipal/spji/android-collecte/data/";
    static final String MET="https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=49.03&lon=2.47";
    static final String SITE="https://www.ville-goussainville.fr/";
    static final String[] LINKS={SITE+"14729-stationnement-et-deplacements.htm",SITE+"16955-les-arretes-de-voirie.htm",
        "https://www.sigidurs.fr/wp-content/uploads/2025/12/CALENDRIER-2026-8p-GOUSSAINVILLE.pdf",
        "https://www.calameo.com/read/005578286d80408b7a5de",
        "https://www.tco.re/competences-et-projets/environnement-et-cadre-de-vie/le-calendrier-des-collectes",
        "https://www.cinor.re/telechargez-votre-calendrier-de-collecte-de-dechets/",
        "https://calendrier.collecte.civis.re/",
        "https://www.casud.re/au-quotidien/preserver-lenvironnement/collecte-et-traitement-des-dechets",
        "https://www.cirest.fr/",
        "https://lannuaire.service-public.gouv.fr/","https://www.openstreetmap.org/copyright"};
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        view=new WebView(this);
        view.setWebChromeClient(new WebChromeClient(){
            public boolean onJsConfirm(WebView browser,String url,String message,JsResult answer){
                new AlertDialog.Builder(Main.this).setMessage(message)
                .setPositiveButton("Supprimer",(d,w)->answer.confirm())
                .setNegativeButton("Annuler",(d,w)->answer.cancel())
                .setOnCancelListener(d->answer.cancel()).show();
                return true;
            }
        });
        view.setOnApplyWindowInsetsListener((v,i)->{
            v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());
            return i;
        });
        WebSettings settings=view.getSettings();
        settings.setUserAgentString(settings.getUserAgentString()+" SPJI/4.18 (github.com/spjistore-cyber/spji-municipal)");
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        view.setWebViewClient(new WebViewClient(){
            public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return true;}
        });
        view.addJavascriptInterface(new Bridge(),"SPJI");
        setContentView(view);
        view.loadUrl("file:///android_asset/index.html");
    }
    static String read(String url,int limit)throws Exception{
        HttpURLConnection c=(HttpURLConnection)new URL(url).openConnection();
        c.setRequestProperty("User-Agent","SPJI/4.18 github.com/spjistore-cyber/spji-municipal");
        c.setConnectTimeout(6000); c.setReadTimeout(9000); c.setInstanceFollowRedirects(false);
        try{
            if(c.getResponseCode()!=200)throw new IOException();
            try(InputStream in=url.endsWith(".gz")?new java.util.zip.GZIPInputStream(c.getInputStream()):c.getInputStream()){
                ByteArrayOutputStream buf=new ByteArrayOutputStream();
                byte[] chunk=new byte[8192];
                for(int n;(n=in.read(chunk))!=-1;){
                    if(buf.size()+n>limit)throw new IOException();
                    buf.write(chunk,0,n);
                }
                return buf.toString("UTF-8");
            }
        }finally{c.disconnect();}
    }
    private String pendingCalendar;
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);
        if(request!=81)return;
        String text=pendingCalendar;
        pendingCalendar=null;
        if(result!=RESULT_OK||data==null||data.getData()==null){
            view.evaluateJavascript("exportDone(0)",null);
            return;
        }
        Uri destination=data.getData();
        new Thread(()->{
            try{
                if(text==null||!"content".equals(destination.getScheme()))throw new IOException();
                try(OutputStream out=getContentResolver().openOutputStream(destination,"wt")){
                    out.write(text.getBytes("UTF-8"));
                }
                runOnUiThread(()->view.evaluateJavascript("exportDone(1)",null));
            }catch(Exception e){runOnUiThread(()->view.evaluateJavascript("exportDone(2)",null));}
        }).start();
    }
    class Bridge {
        @JavascriptInterface public void exportMonth(String text,String month){
            if(text.length()>64000||!text.startsWith("BEGIN:VCALENDAR")||!month.matches("20[0-9][0-9]-(0[1-9]|1[0-2])"))return;
            runOnUiThread(()->{
                if(pendingCalendar!=null)return;
                pendingCalendar=text;
                Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("text/calendar").putExtra(Intent.EXTRA_TITLE,"SPJI-"+month+".ics");
                try{startActivityForResult(i,81);}
                catch(ActivityNotFoundException e){pendingCalendar=null;view.evaluateJavascript("exportDone(2)",null);}
            });
        }
        @JavascriptInterface public void widget(String raw,String palette,String mode){
            try{
                if(raw.length()>150000||palette.length()>100)return;
                JSONArray groups=new JSONArray(raw), colors=new JSONArray(palette);
                if(groups.length()!=4||colors.length()!=4)return;
                for(int i=0;i<4;i++){
                    if(!colors.getString(i).matches("#[a-fA-F0-9]{6}"))return;
                    JSONArray dates=groups.getJSONArray(i);
                    for(int j=0;j<dates.length();j++)java.time.LocalDate.parse(dates.getString(j));
                }
                getSharedPreferences("prefs",0).edit().putString("groups",raw).putString("palette",palette).putString("mode",mode).apply();
                Widget.refresh(Main.this);
            }catch(Exception ignored){}
        }
        @JavascriptInterface public void link(int i){
            if(i>=0&&i<LINKS.length)runOnUiThread(()->{
                try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(LINKS[i])));}
                catch(ActivityNotFoundException ignored){}
            });
        }
        @JavascriptInterface public void searchFrance(String query,int id){
            if(query==null||query.length()<3||query.length()>140)return;
            new Thread(()->{
                String data="null";
                try{
                    String raw=read("https://data.geopf.fr/geocodage/search?q="+URLEncoder.encode(query,"UTF-8")+"&limit=5",100000);
                    JSONArray features=new JSONObject(raw).getJSONArray("features"),out=new JSONArray();
                    for(int i=0;i<Math.min(features.length(),5);i++){
                        JSONObject p=features.getJSONObject(i).getJSONObject("properties");
                        String code=p.optString("citycode");
                        if(code.matches("[0-9][0-9AB][0-9]{3}")&&p.optString("_type","address").equals("address"))
                            out.put(new JSONArray().put(p.getString("label")).put(code).put(p.optString("context"))
                                .put(p.optString("street",p.optString("type").equals("street")?p.optString("name"):""))
                                .put(p.optString("housenumber")).put(features.getJSONObject(i).getJSONObject("geometry").getJSONArray("coordinates")));
                    }
                    data=out.toString();
                }catch(Exception ignored){}
                final String safe=JSONObject.quote(data);
                runOnUiThread(()->view.evaluateJavascript("franceResults("+id+",JSON.parse("+safe+"))",null));
            }).start();
        }
        private void dataset(int id,String kind,String url,int max){
            new Thread(()->{
                try{
                    String raw=read(url,max);
                    String js="localResponse("+id+",'"+kind+"',JSON.parse("+JSONObject.quote(raw)+"))";
                    runOnUiThread(()->view.evaluateJavascript(js,null));
                }catch(Exception ignored){}
            }).start();
        }
        @JavascriptInterface public void localData(int id,String code){
            if(code==null||!code.matches("[0-9][0-9AB][0-9]{3}"))return;
            dataset(id,"feed",BASE+"feed.json",5000000);
            if(code.equals("44109")){
                String base="https://data.nantesmetropole.fr/api/explore/v2.1/catalog/datasets/244400404_";
                dataset(id,"zone",base+"stationnement-nantes-zones/exports/json",1000000);
                dataset(id,"days",base+"jours-collectes-dechets-nantes/exports/json",3000000);
            }
        }
        @JavascriptInterface public void weather(){
            new Thread(()->{
                try{
                    String raw=read(MET,180000);
                    JSONArray series=new JSONObject(raw).getJSONObject("properties").getJSONArray("timeseries");
                    JSONObject h=series.getJSONObject(0);
                    if(Math.abs(java.time.Duration.between(java.time.Instant.parse(h.getString("time")),java.time.Instant.now()).toMinutes())>65)return;
                    JSONObject data=h.getJSONObject("data");
                    int temp=(int)Math.round(data.getJSONObject("instant").getJSONObject("details").getDouble("air_temperature"));
                    double rain=data.getJSONObject("next_1_hours").getJSONObject("details").getDouble("precipitation_amount");
                    double wind=data.getJSONObject("instant").getJSONObject("details").getDouble("wind_speed");
                    if(Double.isFinite(wind)&&Double.isFinite(rain))runOnUiThread(()->view.evaluateJavascript("forecast("+temp+","+rain+","+wind+")",null));
                }catch(Exception ignored){}
            }).start();
        }
        @JavascriptInterface public void sync(){
            new Thread(()->{
                for(String origin:new String[]{BASE,FALLBACK})try{
                    String expected=read(origin+"95280.sha256",128).trim();
                    String raw=read(origin+"95280.json"+(origin.equals(BASE)?"":".gz"),1600000);
                    byte[] digest=MessageDigest.getInstance("SHA-256").digest(raw.getBytes("UTF-8"));
                    if(!expected.equals(String.format("%064x",new java.math.BigInteger(1,digest))))continue;
                    JSONObject data=new JSONObject(raw);
                    if(data.getInt("schema")!=2||!data.getString("code").equals("95280"))continue;
                    runOnUiThread(()->view.evaluateJavascript("refreshCity("+JSONObject.quote(raw)+")",null));
                    break;
                }catch(Exception ignored){}
            }).start();
        }
        @JavascriptInterface public void testNotification(){
            NotificationManager m=getSystemService(NotificationManager.class);
            if(!m.areNotificationsEnabled()){
                runOnUiThread(()->{
                    if(Build.VERSION.SDK_INT>=33)requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},7);
                    else startActivity(new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(android.provider.Settings.EXTRA_APP_PACKAGE,getPackageName()));
                });
                return;
            }
            m.createNotificationChannel(new NotificationChannel("green","Végétaux",3));
            m.notify(5,new Notification.Builder(Main.this,"green").setSmallIcon(android.R.drawable.ic_popup_reminder)
                .setContentTitle("SPJI · Test des notifications").setContentText("Le canal de rappel est actif.").setAutoCancel(true)
                .setContentIntent(Reminders.open(Main.this)).build());
        }
        @JavascriptInterface public void schedule(String dates,String color,boolean enabled){
            try{
                JSONArray list=new JSONArray(dates);
                if(list.length()>1500||!color.matches("#[0-9a-fA-F]{6}"))return;
                for(int i=0;i<list.length();i++)java.time.LocalDate.parse(list.getString(i));
                getSharedPreferences("prefs",0).edit().putString("dates",dates).putString("color",color).putBoolean("enabled",enabled).apply();
                Reminders.plan(Main.this);
                Widget.refresh(Main.this);
                if(enabled&&Build.VERSION.SDK_INT>=33&&checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0)
                    runOnUiThread(()->requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},7));
            }catch(Exception ignored){}
        }
    }
}
