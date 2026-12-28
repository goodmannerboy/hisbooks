package io.github.goodmannerboy.hisclass;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class FirstPageTest {
    private static final int START = 1;
    private static final int FINISH = 2;
    private static final int FAIL = 3;
    private static final int ABORT = 4;

    /** 몇 번째 신호에서 «열림»이 났는지(1부터). 없으면 0, 두 번이면 -1. */
    private static int when(int... events) {
        FirstPage page = new FirstPage();
        int at = 0;
        for (int i = 0; i < events.length; i++) {
            if (page.opened(events[i])) at = at == 0 ? i + 1 : -1;
        }
        return at;
    }

    @Test
    public void 열리면_한_번만() {
        assertEquals(2, when(START, FINISH));
        assertEquals(2, when(START, FINISH, START, FINISH));
        assertEquals(1, when(FINISH, FINISH));
    }

    @Test
    public void 인터넷_없음_쪽은_세지_않음() {
        assertEquals(0, when(START, FAIL));
        assertEquals(0, when(START, FAIL, FINISH));
        assertEquals(0, when(FAIL, FINISH, FINISH));
    }

    @Test
    public void 다시_불러와_열리면_그때() {
        assertEquals(5, when(START, FAIL, FINISH, START, FINISH));
    }

    @Test
    public void 다른_쪽으로_넘어가며_끊긴_것은_그다음_쪽으로() {
        assertEquals(4, when(START, ABORT, START, FINISH));
    }
}
