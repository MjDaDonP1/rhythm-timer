/*
 * Rhythm Timer
 * Copyright (C) 2026 Marvin Jaenich (ColdFro Games) - https://coldfrogames.online
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version. See the LICENSE file for details.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package com.marvin.rhythmtimer;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Bundle;
import android.os.Vibrator;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {

    private WebView web;
    private SharedPreferences prefs;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        prefs = getSharedPreferences("rhythm_timer", Context.MODE_PRIVATE);

        // Bildschirm bleibt an, solange die App im Vordergrund ist
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setUseWideViewPort(false);
        s.setLoadWithOverviewMode(false);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setTextZoom(100);

        web.setWebViewClient(new Links());
        web.setWebChromeClient(new WebChromeClient());
        web.setBackgroundColor(0xFF0D2E0D);
        web.setOverScrollMode(WebView.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);

        web.addJavascriptInterface(new Bridge(), "Android");

        setContentView(web);
        hideSystemBars();

        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideSystemBars();
    }

    // Kein Actionbar-, Status- oder Navigationsbalken: echtes Vollbild
    private void hideSystemBars() {
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }

    // Zurück-Taste geht an die App, damit sie nachfragen kann
    @Override
    public void onBackPressed() {
        if (web != null) {
            web.evaluateJavascript("window.onAndroidBack && window.onAndroidBack();", null);
        } else {
            super.onBackPressed();
        }
    }

    // Links (Impressum, Datenschutz, E-Mail) öffnet das Handy in Browser oder Mail-App.
    // Die App selbst hat keine Internetberechtigung und lädt nichts.
    private class Links extends WebViewClient {
        @Override
        public boolean shouldOverrideUrlLoading(WebView view, String url) {
            if (url.startsWith("https://") || url.startsWith("mailto:")) {
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
                } catch (ActivityNotFoundException e) {
                    // kein Browser oder Mailprogramm vorhanden
                }
            }
            return true;
        }
    }

    private class Bridge {

        @JavascriptInterface
        public String load() {
            return prefs.getString("history", "");
        }

        @JavascriptInterface
        public void save(String json) {
            prefs.edit().putString("history", json).apply();
        }

        // Vibration nativ, weil navigator.vibrate in der WebView nicht zuverlässig ist.
        // Erwartet Millisekunden wie die Web-API: "200" oder "500,200,500".
        @JavascriptInterface
        public void vibrate(String pattern) {
            Vibrator v = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
            if (v == null || !v.hasVibrator() || pattern == null) return;
            try {
                String[] parts = pattern.split(",");
                long[] timings = new long[parts.length + 1];
                timings[0] = 0; // Android: erster Wert = Wartezeit vor dem Start
                for (int i = 0; i < parts.length; i++) {
                    timings[i + 1] = Math.max(0, Long.parseLong(parts[i].trim()));
                }
                v.vibrate(timings, -1);
            } catch (NumberFormatException e) {
                // ungültiges Muster ignorieren
            }
        }

        @JavascriptInterface
        public void exitApp() {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    finishAndRemoveTask();
                }
            });
        }
    }
}
