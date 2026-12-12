package fr.spji.collectes;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebView;
import android.view.View;

public class Main extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        WebView browser = new WebView(this);
        browser.setOnApplyWindowInsetsListener((view, insets) -> {
            view.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                            insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            return insets;
        });
        browser.getSettings().setJavaScriptEnabled(true);
        browser.getSettings().setDomStorageEnabled(true);
        browser.getSettings().setAllowFileAccess(false);
        browser.loadUrl("file:///android_asset/index.html");
        setContentView(browser);
    }
}
