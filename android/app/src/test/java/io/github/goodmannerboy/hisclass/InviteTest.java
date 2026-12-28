package io.github.goodmannerboy.hisclass;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;

import org.junit.Test;

public class InviteTest {
    private static final String A = "0123456789abcdef0123456789abcdef";
    private static final String B = "ffffffffffffffff0000000000000000";
    private static final String PAGE = "https://goodmannerboy.github.io/hisbooks/class-app.html?c=";

    private static void check(String text, String code, String who) {
        Invite got = Invite.find(text);
        assertNotNull(text, got);
        assertEquals(text, code, got.code);
        assertEquals(text, who, got.who);
    }

    @Test
    public void 정상() {
        check("hc-" + A + "-s", A, "s");
        check("hc-" + A + "-p", A, "p");
        check("hc-" + A, A, "");
        assertEquals(PAGE + A + "&w=s", Invite.find("hc-" + A + "-s").url());
        assertEquals(PAGE + A + "&w=p", Invite.find("hc-" + A + "-p").url());
        assertEquals(PAGE + A, Invite.find("hc-" + A).url());
    }

    @Test
    public void 앞뒤에_다른_값() {
        check("utm_source=x&utm_medium=y&hc-" + A + "-s&utm_campaign=z", A, "s");
        check("utm_content=hc-" + A + "-p&gclid=1", A, "p");
        check("referrer=hc-" + A + "&utm_source=x", A, "");
    }

    @Test
    public void 한_번_더_인코딩() {
        check("referrer%3Dhc-" + A + "-s%26utm_source%3Dx", A, "s");
        check("hc%2D" + A + "%2Dp", A, "p");
        check("hc%252D" + A + "%252Ds", A, "s");
    }

    @Test
    public void 대문자는_소문자로() {
        check("HC-" + A.toUpperCase(java.util.Locale.ROOT) + "-S", A, "s");
    }

    @Test
    public void 짧은_코드는_버림() {
        assertNull(Invite.find("hc-" + A.substring(1) + "-s"));
        assertNull(Invite.find("hc-"));
        assertNull(Invite.find("hc-" + A.substring(1) + "g-s"));
    }

    @Test
    public void 빈_글과_없음() {
        assertNull(Invite.find(null));
        assertNull(Invite.find(""));
        assertNull(Invite.find("utm_source=(not%20set)&utm_medium=(not%20set)"));
        assertNull(Invite.find("utm_source=google-play&utm_medium=organic"));
        assertNull(Invite.find("%"));
        assertNull(Invite.find("%zz%2"));
    }

    @Test
    public void 두_개면_첫_번째() {
        check("hc-" + A + "-s&hc-" + B + "-p", A, "s");
        check("hc-" + A + "00&hc-" + B + "-p", B, "p");
    }

    @Test
    public void 뒤에_글자가_바로_붙음() {
        assertNull(Invite.find("hc-" + A + "0"));
        assertNull(Invite.find("hc-" + A + "xyz-s"));
        check("hc-" + A + "-student", A, "");
        check("hc-" + A + "-x", A, "");
    }
}
