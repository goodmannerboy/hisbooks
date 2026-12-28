package io.github.goodmannerboy.hisclass;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import org.junit.Test;

public class ClassLinksTest {
    private static final String H = "https://goodmannerboy.github.io/hisbooks/";

    private static void same(String url) {
        assertEquals(url, ClassLinks.accept(url));
    }

    @Test
    public void 두_쪽은_그대로() {
        same(H + "class.html");
        same(H + "class.html?demo=1");
        same(H + "class.html?n=1#v=01234567-89ab-cdef-0123-456789abcdef");
        same(H + "class.html#n=a,b");
        same(H + "class-app.html?c=0123456789abcdef0123456789abcdef&w=s");
        same(H + "class-app.html?c=%ED%95%98#a%20b?c");
    }

    @Test
    public void 서버_이름은_대소문자를_가리지_않음() {
        assertEquals(H + "class.html?a=B", ClassLinks.accept(
                "HTTPS://GoodMannerBoy.github.io/hisbooks/class.html?a=B"));
    }

    @Test
    public void 나머지는_받지_않음() {
        String[] no = {
            null, "", "class.html",
            H, H + "index.html", H + "class-admin.html", H + "class.html/x", H + "class.htmlx",
            H + "class-app.html.bak", H + "Class.html", H + "../hisbooks/class.html",
            "http://goodmannerboy.github.io/hisbooks/class.html",
            "https://example.com/hisbooks/class.html",
            "https://goodmannerboy.github.io.example.com/hisbooks/class.html",
            "https://goodmannerboy.github.io:8443/hisbooks/class.html",
            "https://goodmannerboy.github.io@example.com/hisbooks/class.html",
            "https://a@goodmannerboy.github.io/hisbooks/class.html",
            "javascript:alert(1)", "content://x/hisbooks/class.html",
        };
        for (String url : no) assertNull(url, ClassLinks.accept(url));
    }

    private static void inApp(String expected, String url) {
        assertEquals(expected, ClassLinks.inApp(url));
        // 두 번 붙지 않고, 붙은 주소도 그대로 받음
        assertEquals(expected, ClassLinks.inApp(expected));
        assertEquals(expected, ClassLinks.accept(expected));
    }

    @Test
    public void 앱_표시를_한_번만_붙임() {
        String code = "0123456789abcdef0123456789abcdef";
        inApp(H + "class.html?app=1", ClassLinks.HOME);
        inApp(H + "class-app.html?c=" + code + "&w=s&app=1", Invite.find("hc-" + code + "-s").url());
        inApp(H + "class-app.html?c=" + code + "&app=1", Invite.find("hc-" + code).url());
        inApp(H + "class.html?demo=1&t=2&app=1", H + "class.html?demo=1&t=2");
        inApp(H + "class.html?n=1&app=1#v=a?b&app=1", H + "class.html?n=1#v=a?b&app=1");
        inApp(H + "class.html?app=1#n=a,b", H + "class.html#n=a,b");
        inApp(H + "class-app.html?c=%ED%95%98&app=1#a%20b", H + "class-app.html?c=%ED%95%98#a%20b");
        inApp(H + "class.html?app=1", H + "class.html?");
        inApp(H + "class.html?a=1&app=1", H + "class.html?a=1&");
    }

    @Test
    public void 이미_있는_앱_표시와_비슷한_이름() {
        inApp(H + "class.html?app=1&n=1#x", H + "class.html?app=1&n=1#x");
        inApp(H + "class.html?n=1&app=1&t=2", H + "class.html?n=1&app=1&t=2");
        inApp(H + "class.html?app=12&app=1", H + "class.html?app=12");
        inApp(H + "class.html?myapp=1&app=1", H + "class.html?myapp=1");
    }
}
