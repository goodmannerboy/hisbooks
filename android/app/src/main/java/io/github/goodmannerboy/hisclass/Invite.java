package io.github.goodmannerboy.hisclass;

import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** 스토어가 넘겨 준 글 속의 설치 코드. 꼴 = hc-(32자 16진수)-(s 또는 p). 안드로이드에 기대지 않음. */
final class Invite {
    /** 코드 바로 뒤에 글자나 숫자가 더 붙어 있으면 온전한 코드가 아님. */
    private static final Pattern SHAPE = Pattern.compile(
            "hc-([0-9a-f]{32})(?![0-9a-z])(?:-([sp])(?![0-9a-z]))?", Pattern.CASE_INSENSITIVE);

    final String code;
    /** s 학생 폰 · p 학부모님 폰 · 모르면 빈 글. */
    final String who;

    private Invite(String code, String who) {
        this.code = code;
        this.who = who;
    }

    /** 첫 코드를 찾음. 없으면 null. 가는 길에 인코딩이 겹쳤으면 두 번까지 풀어 봄. */
    static Invite find(String text) {
        String t = text;
        for (int i = 0; t != null && i < 3; i++) {
            Matcher m = SHAPE.matcher(t);
            if (m.find()) {
                String who = m.group(2);
                return new Invite(m.group(1).toLowerCase(Locale.ROOT),
                        who == null ? "" : who.toLowerCase(Locale.ROOT));
            }
            String next = decode(t);
            if (next.equals(t)) return null;
            t = next;
        }
        return null;
    }

    String url() {
        return ClassLinks.INVITE + "?c=" + code + (who.isEmpty() ? "" : "&w=" + who);
    }

    /** %XX 만 풂. 깨진 자리는 그대로 둠. */
    private static String decode(String s) {
        StringBuilder out = new StringBuilder(s.length());
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '%' && i + 2 < s.length()) {
                int hi = Character.digit(s.charAt(i + 1), 16);
                int lo = Character.digit(s.charAt(i + 2), 16);
                if (hi >= 0 && lo >= 0) {
                    out.append((char) (hi * 16 + lo));
                    i += 2;
                    continue;
                }
            }
            out.append(c);
        }
        return out.toString();
    }
}
