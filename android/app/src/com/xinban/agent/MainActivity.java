package com.xinban.agent;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.ViewGroup;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;

/**
 * 心伴 Agent 安卓壳：加载已发布的 PWA 站点，全屏 WebView 呈现。
 * 只负责容器能力（JS、本地存储、返回键、局域网 http 桥接），业务逻辑全部在网页端。
 */
public class MainActivity extends Activity {

    private static final String START_URL =
            "https://xinban-agent-41064.app.workbuddy.host/?sharecode=WQRFLC65M5";

    private WebView web;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);

        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#f4faf7"));
        web.setLayoutParams(new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setLoadsImagesAutomatically(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        // 允许 HTTPS 页面访问局域网内的 http 桥接服务
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        s.setUserAgentString(s.getUserAgentString() + " XinbanAgent/0.1.2");

        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new AppWebClient(START_URL, offlinePage()));

        setContentView(web);
        if (saved == null) {
            web.loadUrl(START_URL);
        } else {
            web.restoreState(saved);
        }
    }

    private String offlinePage() {
        return "<!doctype html><html><head><meta charset='utf-8'>"
                + "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                + "<style>html,body{height:100%;margin:0;background:#f4faf7;color:#0d2b26;"
                + "font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif}"
                + "div{height:100%;display:flex;flex-direction:column;align-items:center;"
                + "justify-content:center;gap:14px;padding:0 28px;text-align:center}"
                + "b{font-size:17px}p{font-size:14px;color:#5b756d;line-height:1.6;margin:0}"
                + "button{margin-top:8px;border:0;border-radius:12px;padding:11px 26px;"
                + "background:#17b88a;color:#fff;font-size:15px}"
                + "</style></head><body><div><b>暂时连不上服务器</b>"
                + "<p>请检查手机网络后重试。<br>机器人控制需要与电脑或机器人处于同一网络。</p>"
                + "<button onclick='location.href=\"" + START_URL + "\"'>重新加载</button>"
                + "</div></body></html>";
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.loadUrl("about:blank");
            web.destroy();
        }
        super.onDestroy();
    }
}
