import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_spacing.dart';

enum AppButtonVariant { primary, secondary, tertiary }

/// The app's single button component (ui_plan.md §5).
///
/// - [onPressed] null renders the disabled state.
/// - [isLoading] shows a spinner, blocks taps and keeps the label for
///   screen readers.
/// - [expand] fills the available width, capped at 440 (the auth column width) so buttons never
///   stretch across wide layouts.
class AppButton extends StatelessWidget {
  const AppButton({
    super.key,
    required this.label,
    required this.onPressed,
    this.variant = AppButtonVariant.primary,
    this.icon,
    this.isLoading = false,
    this.expand = true,
  });

  final String label;
  final VoidCallback? onPressed;
  final AppButtonVariant variant;
  final IconData? icon;
  final bool isLoading;
  final bool expand;

  @override
  Widget build(BuildContext context) {
    final action = isLoading ? null : onPressed;
    final child = _ButtonContent(
      label: label,
      icon: icon,
      isLoading: isLoading,
    );

    final button = switch (variant) {
      AppButtonVariant.primary => FilledButton(onPressed: action, child: child),
      AppButtonVariant.secondary => OutlinedButton(
        onPressed: action,
        child: child,
      ),
      AppButtonVariant.tertiary => TextButton(onPressed: action, child: child),
    };

    // The Material button already exposes itself to screen readers; only
    // the loading state needs a replacement label (the spinner has none).
    final semantic = isLoading
        ? Semantics(
            button: true,
            enabled: false,
            label: '$label, in progress',
            excludeSemantics: true,
            child: button,
          )
        : button;

    if (!expand) return semantic;
    // Align loosens a parent's tight width (e.g. a stretched Column) so the
    // width cap holds on wide layouts.
    return Align(
      alignment: AlignmentDirectional.centerStart,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: AppSizes.maxButtonWidth),
        child: SizedBox(width: double.infinity, child: semantic),
      ),
    );
  }
}

class _ButtonContent extends StatelessWidget {
  const _ButtonContent({
    required this.label,
    this.icon,
    required this.isLoading,
  });

  final String label;
  final IconData? icon;
  final bool isLoading;

  @override
  Widget build(BuildContext context) {
    if (isLoading) {
      return const SizedBox.square(
        dimension: 22,
        child: CircularProgressIndicator(strokeWidth: 2.5),
      );
    }
    // Labels wrap rather than truncate so they survive 200% text scale.
    final text = Text(label, textAlign: TextAlign.center);
    if (icon == null) return text;
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 22),
        const SizedBox(width: AppSpacing.xs),
        Flexible(child: text),
      ],
    );
  }
}
