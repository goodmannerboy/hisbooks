# 매니페스트에 적힌 클래스는 조립 도구가 저절로 남김. 여기서는 오류 기록을 읽을 수 있게만 함
-keepattributes SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile

# 라이브러리가 조립 때만 쓰는 표시 클래스
-dontwarn com.google.errorprone.annotations.**
-dontwarn com.google.j2objc.annotations.**
-dontwarn org.checkerframework.**
-dontwarn org.jspecify.annotations.**
-dontwarn javax.annotation.**
