package com.xinban.agent;

import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** 页面导航与断网兜底，独立成类，避免匿名内部类带来的 dex 兼容问题。 */
public class AppWebClient extends WebViewClient {

    private final String homeUrl;
    private final String offlineHtml;

    public AppWebClient(String homeUrl, String offlineHtml) {
        this.homeUrl = homeUrl;
        this.offlineHtml = offlineHtml;
    }

    @Override
    public boolean shouldOverrideUrlLoading(WebView view, String url) {
        view.loadUrl(url);
        return true;
    }

    @Override
    public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
        view.loadUrl(request.getUrl().toString());
        return true;
    }

    @Override
    public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
        if (request != null && request.isForMainFrame()) {
            view.loadDataWithBaseURL(null, offlineHtml, "text/html", "utf-8", null);
        }
    }

    @Override
    public void onReceivedError(WebView view, int errorCode, String description, String failingUrl) {
        view.loadDataWithBaseURL(null, offlineHtml, "text/html", "utf-8", null);
    }
}
