import 'package:material_ui/material_ui.dart';

import 'app_colors.dart';

/// A foreground/background colour pair for one status (D-039). Status
/// colour is always paired with a text label and an icon.
@immutable
class StatusColors {
  const StatusColors({required this.foreground, required this.background});

  final Color foreground;
  final Color background;

  static StatusColors lerp(StatusColors a, StatusColors b, double t) =>
      StatusColors(
        foreground: Color.lerp(a.foreground, b.foreground, t)!,
        background: Color.lerp(a.background, b.background, t)!,
      );
}

/// Design tokens that have no slot in [ColorScheme].
@immutable
class AppTokens extends ThemeExtension<AppTokens> {
  const AppTokens({
    required this.ink,
    required this.inkMuted,
    required this.hairline,
    required this.taken,
    required this.due,
    required this.upcoming,
    required this.missed,
    required this.skipped,
  });

  final Color ink;
  final Color inkMuted;
  final Color hairline;
  final StatusColors taken;
  final StatusColors due;
  final StatusColors upcoming;
  final StatusColors missed;
  final StatusColors skipped;

  static const light = AppTokens(
    ink: AppColors.ink,
    inkMuted: AppColors.inkMuted,
    hairline: AppColors.hairline,
    taken: StatusColors(
      foreground: Color(0xFF24734F),
      background: Color(0xFFE7F2EC),
    ),
    // The brief's #A96512 darkened to keep 4.5:1 on its tint.
    due: StatusColors(
      foreground: Color(0xFF8F540C),
      background: Color(0xFFFBF0E2),
    ),
    upcoming: StatusColors(
      foreground: Color(0xFF315F8A),
      background: Color(0xFFE9F0F7),
    ),
    missed: StatusColors(
      foreground: Color(0xFFB33A3A),
      background: Color(0xFFF8E9E9),
    ),
    skipped: StatusColors(
      foreground: Color(0xFF5C6D72),
      background: Color(0xFFEEF2F3),
    ),
  );

  static const dark = AppTokens(
    ink: AppColors.inkDark,
    inkMuted: AppColors.inkMutedDark,
    hairline: AppColors.hairlineDark,
    taken: StatusColors(
      foreground: Color(0xFF8BD3AE),
      background: Color(0xFF173327),
    ),
    due: StatusColors(
      foreground: Color(0xFFF0C27E),
      background: Color(0xFF3A2C15),
    ),
    upcoming: StatusColors(
      foreground: Color(0xFFA7C7EC),
      background: Color(0xFF1A2B3D),
    ),
    missed: StatusColors(
      foreground: Color(0xFFF2A3A3),
      background: Color(0xFF3E1D1D),
    ),
    skipped: StatusColors(
      foreground: Color(0xFFB4C2C5),
      background: Color(0xFF243033),
    ),
  );

  @override
  AppTokens copyWith() => this;

  @override
  AppTokens lerp(AppTokens? other, double t) {
    if (other == null) return this;
    return AppTokens(
      ink: Color.lerp(ink, other.ink, t)!,
      inkMuted: Color.lerp(inkMuted, other.inkMuted, t)!,
      hairline: Color.lerp(hairline, other.hairline, t)!,
      taken: StatusColors.lerp(taken, other.taken, t),
      due: StatusColors.lerp(due, other.due, t),
      upcoming: StatusColors.lerp(upcoming, other.upcoming, t),
      missed: StatusColors.lerp(missed, other.missed, t),
      skipped: StatusColors.lerp(skipped, other.skipped, t),
    );
  }
}

extension AppTokensContext on BuildContext {
  AppTokens get tokens => Theme.of(this).extension<AppTokens>()!;
}
