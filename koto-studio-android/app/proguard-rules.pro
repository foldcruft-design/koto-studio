# Koto Studio ProGuard / R8 Rules
-keepattributes *Annotation*,Signature,InnerClasses,EnclosingMethod
-keep class kotlinx.serialization.** { *; }
-keep class com.koto.studio.domain.model.** { *; }
-keep class com.koto.studio.integration.** { *; }
-keep class com.chaquo.python.** { *; }
-keep class com.koto.studio.python.** { *; }
-dontwarn io.github.rosemoe.sora.**
