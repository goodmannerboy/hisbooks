package io.github.goodmannerboy.hisclass;

/** 앱이 여는 주소 두 쪽. 안드로이드에 기대지 않음. */
final class ClassLinks {
    private static final String ORIGIN = "https://goodmannerboy.github.io";
    private static final String CLASS_PATH = "/hisbooks/class.html";
    private static final String INVITE_PATH = "/hisbooks/class-app.html";

    /** 코드가 없을 때 여는 쪽. */
    static final String HOME = ORIGIN + CLASS_PATH;
    /** 설치 코드를 받는 쪽. */
    static final String INVITE = ORIGIN + INVITE_PATH;

    private ClassLinks() {}

    /** 우리 두 쪽이면 물음표 뒤와 # 뒤를 그대로 둔 주소, 아니면 null. */
    static String accept(String raw) {
        if (raw == null || !raw.regionMatches(true, 0, ORIGIN, 0, ORIGIN.length())) return null;
        String rest = raw.substring(ORIGIN.length());
        for (String path : new String[] {CLASS_PATH, INVITE_PATH}) {
            if (!rest.startsWith(path)) continue;
            String tail = rest.substring(path.length());
            if (tail.isEmpty() || tail.charAt(0) == '?' || tail.charAt(0) == '#') {
                return ORIGIN + path + tail;
            }
        }
        return null;
    }
}
