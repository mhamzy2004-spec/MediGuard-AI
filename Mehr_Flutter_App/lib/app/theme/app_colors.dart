import 'package:material_ui/material_ui.dart';

/// Raw colour values: the calm teal palette from
/// doc/MediGuard_AI_UI_Redesign_Brief §3 (D-039). Widgets never read these
/// directly: use `Theme.of(context).colorScheme` or `context.tokens`.
abstract final class AppColors {
  // Light
  static const primary = Color(0xFF174C55);
  static const primaryVariant = Color(0xFF236B70);
  static const accent = Color(0xFF27878A);
  static const onPrimary = Color(0xFFFFFFFF);
  static const softTeal = Color(0xFFE8F2F1);
  static const background = Color(0xFFF5F8F8);
  static const surface = Color(0xFFFFFFFF);
  static const ink = Color(0xFF172B32);

  /// The brief's #66777C darkened slightly: it is 4.4:1 on [background],
  /// under the 4.5:1 minimum for body text; this is 5:1.
  static const inkMuted = Color(0xFF5C6D72);

  /// Input borders: 3:1 against white, as WCAG asks of control boundaries.
  static const outline = Color(0xFF7E8F93);
  static const hairline = Color(0xFFDCE5E6);
  static const error = Color(0xFFB33A3A);

  // Dark: the same roles, lightened for contrast on a dark slate.
  static const primaryDark = Color(0xFF7CC8C9);
  static const primaryVariantDark = Color(0xFF9AD6D6);
  static const accentDark = Color(0xFF5DB8B9);
  static const onPrimaryDark = Color(0xFF0B2E33);
  static const softTealDark = Color(0xFF1D3B40);
  static const onSoftTealDark = Color(0xFFCDE9E8);
  static const backgroundDark = Color(0xFF0E1719);
  static const surfaceDark = Color(0xFF162225);
  static const inkDark = Color(0xFFE4ECED);
  static const inkMutedDark = Color(0xFFA3B3B6);
  static const outlineDark = Color(0xFF6F8286);
  static const hairlineDark = Color(0xFF263538);
  static const errorDark = Color(0xFFF2A3A3);
}
