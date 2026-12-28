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
}
