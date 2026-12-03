import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_spacing.dart';

/// Flat white surface with a hairline border and no shadow (D-039). Tappable when
/// [onTap] is set, with the ripple clipped to the card shape.
class AppCard extends StatelessWidget {
  const AppCard({
    super.key,
    required this.child,
    this.onTap,
    this.padding = const EdgeInsets.all(AppSpacing.md),
    this.semanticLabel,
    this.color,
  });

  final Widget child;
  final VoidCallback? onTap;
  final EdgeInsetsGeometry padding;
  final String? semanticLabel;

  /// Soft-tint variant (e.g. `colorScheme.primaryContainer`), borderless.
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final card = Card(
      clipBehavior: Clip.antiAlias,
      color: color,
      shape: color == null
          ? null
          : RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(AppRadius.card),
            ),
      child: InkWell(
        onTap: onTap,
        child: Padding(padding: padding, child: child),
      ),
    );
    if (semanticLabel == null) return card;
    // One node with one label and the tap action, instead of the label on
    // a wrapper and the action on a nested, unlabelled node.
    return Semantics(
      label: semanticLabel,
      button: onTap != null,
      onTap: onTap,
      excludeSemantics: true,
      child: card,
    );
  }
}
