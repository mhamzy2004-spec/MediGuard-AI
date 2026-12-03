import 'package:material_ui/material_ui.dart';

import 'app_colors.dart';
import 'app_spacing.dart';
import 'app_text.dart';
import 'app_tokens.dart';

/// Light and dark [ThemeData] built from the design tokens (D-039, D-041):
/// flat surfaces with hairline borders, 56 px controls, a white tab bar
/// without the coloured pill.
abstract final class AppTheme {
  static ThemeData get light => _build(
    const ColorScheme(
      brightness: Brightness.light,
      primary: AppColors.primary,
      onPrimary: AppColors.onPrimary,
      primaryContainer: AppColors.softTeal,
      onPrimaryContainer: AppColors.primary,
      secondary: AppColors.primaryVariant,
      onSecondary: AppColors.onPrimary,
      secondaryContainer: AppColors.softTeal,
      onSecondaryContainer: AppColors.primary,
      tertiary: AppColors.accent,
      onTertiary: AppColors.onPrimary,
      error: AppColors.error,
      onError: AppColors.onPrimary,
      surface: AppColors.surface,
      onSurface: AppColors.ink,
      onSurfaceVariant: AppColors.inkMuted,
      surfaceContainerLowest: AppColors.background,
      outline: AppColors.outline,
      outlineVariant: AppColors.hairline,
    ),
    AppTokens.light,
    AppColors.background,
  );

  static ThemeData get dark => _build(
    const ColorScheme(
      brightness: Brightness.dark,
      primary: AppColors.primaryDark,
      onPrimary: AppColors.onPrimaryDark,
      primaryContainer: AppColors.softTealDark,
      onPrimaryContainer: AppColors.onSoftTealDark,
      secondary: AppColors.primaryVariantDark,
      onSecondary: AppColors.onPrimaryDark,
      secondaryContainer: AppColors.softTealDark,
      onSecondaryContainer: AppColors.onSoftTealDark,
      tertiary: AppColors.accentDark,
      onTertiary: AppColors.onPrimaryDark,
      error: AppColors.errorDark,
      onError: AppColors.onPrimaryDark,
      surface: AppColors.surfaceDark,
      onSurface: AppColors.inkDark,
      onSurfaceVariant: AppColors.inkMutedDark,
      surfaceContainerLowest: AppColors.backgroundDark,
      outline: AppColors.outlineDark,
      outlineVariant: AppColors.hairlineDark,
    ),
    AppTokens.dark,
    AppColors.backgroundDark,
  );

  static ThemeData _build(
    ColorScheme scheme,
    AppTokens tokens,
    Color background,
  ) {
    final text = AppText.textTheme(tokens.ink, tokens.inkMuted);
    final buttonShape = RoundedRectangleBorder(
      borderRadius: BorderRadius.circular(AppRadius.button),
    );
    OutlineInputBorder border(Color color, [double width = 1]) =>
        OutlineInputBorder(
          borderRadius: BorderRadius.circular(AppRadius.control),
          borderSide: BorderSide(color: color, width: width),
        );
    const buttonSize = Size(AppSizes.minTarget, AppSizes.controlHeight);
    Color selected(Set<WidgetState> states) =>
        states.contains(WidgetState.selected)
        ? scheme.primary
        : tokens.inkMuted;

    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: background,
      canvasColor: background,
      fontFamily: AppText.fontFamily,
      textTheme: text,
      extensions: [tokens],
      cardTheme: CardThemeData(
        color: scheme.surface,
        elevation: 0,
        margin: EdgeInsets.zero,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppRadius.card),
          side: BorderSide(color: tokens.hairline),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: scheme.surface,
        // 56 px tall fields: a 24 px line + 2 × 16 padding.
        contentPadding: const EdgeInsets.symmetric(
          horizontal: AppSpacing.md,
          vertical: AppSpacing.md,
        ),
        isDense: true,
        labelStyle: text.bodyLarge?.copyWith(color: tokens.inkMuted),
        floatingLabelStyle: text.labelMedium?.copyWith(color: scheme.primary),
        hintStyle: text.bodyLarge?.copyWith(color: tokens.inkMuted),
        errorStyle: text.bodySmall?.copyWith(color: scheme.error),
        border: border(scheme.outline),
        enabledBorder: border(scheme.outline),
        focusedBorder: border(scheme.primary, 2),
        errorBorder: border(scheme.error),
        focusedErrorBorder: border(scheme.error, 2),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          minimumSize: buttonSize,
          shape: buttonShape,
          textStyle: text.labelLarge,
          elevation: 0,
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          minimumSize: buttonSize,
          shape: buttonShape,
          textStyle: text.labelLarge,
          foregroundColor: scheme.primary,
          backgroundColor: scheme.surface,
          side: BorderSide(color: tokens.hairline, width: 1.5),
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(
          minimumSize: const Size(AppSizes.minTarget, AppSizes.minTarget),
          shape: buttonShape,
          textStyle: text.labelLarge,
          foregroundColor: scheme.secondary,
        ),
      ),
      progressIndicatorTheme: ProgressIndicatorThemeData(
        color: scheme.tertiary,
        linearTrackColor: scheme.primaryContainer,
        linearMinHeight: 6,
      ),
      navigationBarTheme: NavigationBarThemeData(
        height: 72,
        backgroundColor: scheme.surface,
        indicatorColor: Colors.transparent,
        surfaceTintColor: Colors.transparent,
        elevation: 0,
        labelTextStyle: WidgetStateProperty.resolveWith(
          (states) => text.labelMedium?.copyWith(
            color: selected(states),
            fontWeight: states.contains(WidgetState.selected)
                ? FontWeight.w700
                : FontWeight.w500,
          ),
        ),
        iconTheme: WidgetStateProperty.resolveWith(
          (states) => IconThemeData(size: 26, color: selected(states)),
        ),
      ),
      navigationRailTheme: NavigationRailThemeData(
        backgroundColor: scheme.surface,
        indicatorColor: scheme.primaryContainer,
        selectedIconTheme: IconThemeData(color: scheme.primary),
        unselectedIconTheme: IconThemeData(color: tokens.inkMuted),
        selectedLabelTextStyle: text.labelLarge?.copyWith(
          color: scheme.primary,
        ),
        unselectedLabelTextStyle: text.labelLarge?.copyWith(
          color: tokens.inkMuted,
          fontWeight: FontWeight.w500,
        ),
      ),
      dividerTheme: DividerThemeData(
        color: tokens.hairline,
        thickness: 1,
        space: 1,
      ),
      bottomSheetTheme: BottomSheetThemeData(
        backgroundColor: scheme.surface,
        surfaceTintColor: Colors.transparent,
        shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(
            top: Radius.circular(AppRadius.sheet),
          ),
        ),
      ),
      snackBarTheme: SnackBarThemeData(
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppRadius.control),
        ),
      ),
    );
  }
}
