import 'package:material_ui/material_ui.dart';

/// Type scale in Inter from the redesign brief §3 (D-041):
/// screen title 24, next-dose time 32, section title 18, medicine name 17,
/// body 16/14, labels and metadata 12–13.
abstract final class AppText {
  static const fontFamily = 'Inter';

  /// Tabular figures so dose times line up in columns.
  static const tabular = [FontFeature.tabularFigures()];

  static TextTheme textTheme(Color ink, Color inkMuted) {
    TextStyle style(
      double size,
      double height,
      FontWeight weight, {
      Color? color,
      double tracking = 0,
    }) => TextStyle(
      fontFamily: fontFamily,
      fontSize: size,
      height: height / size,
      fontWeight: weight,
      color: color ?? ink,
      letterSpacing: tracking,
    );

    return TextTheme(
      // Next-dose time.
      displaySmall: style(32, 40, FontWeight.w700, tracking: -0.6),
      // Auth screen titles.
      headlineMedium: style(26, 32, FontWeight.w600, tracking: -0.4),
      // Screen titles.
      headlineSmall: style(24, 32, FontWeight.w600, tracking: -0.3),
      // Section titles.
      titleLarge: style(18, 26, FontWeight.w600, tracking: -0.1),
      // Medicine names.
      titleMedium: style(17, 24, FontWeight.w600),
      titleSmall: style(15, 20, FontWeight.w600),
      bodyLarge: style(16, 24, FontWeight.w400),
      bodyMedium: style(14, 20, FontWeight.w400, color: inkMuted),
      bodySmall: style(12, 16, FontWeight.w400, color: inkMuted),
      // Buttons.
      labelLarge: style(16, 20, FontWeight.w600),
      labelMedium: style(13, 16, FontWeight.w600),
      labelSmall: style(12, 16, FontWeight.w500),
    );
  }
}
