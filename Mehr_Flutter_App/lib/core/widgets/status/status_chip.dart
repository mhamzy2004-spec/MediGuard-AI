import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_spacing.dart';
import 'status_kind.dart';

/// Pill-shaped status label: icon + text on the status colour pair.
/// [dense] is the list-row size.
class StatusChip extends StatelessWidget {
  const StatusChip(this.kind, {super.key, this.label, this.dense = false});

  final StatusKind kind;

  /// Overrides the default label, e.g. "Taken at 08:05".
  final String? label;
  final bool dense;

  @override
  Widget build(BuildContext context) {
    final colors = kind.colors(context);
    final text = Theme.of(context).textTheme;
    return Semantics(
      label: 'Status: ${label ?? kind.label}',
      excludeSemantics: true,
      child: Container(
        padding: EdgeInsets.symmetric(
          horizontal: dense ? AppSpacing.xs : AppSpacing.sm - 2,
          vertical: dense ? 2 : AppSpacing.xxs,
        ),
        decoration: BoxDecoration(
          color: colors.background,
          borderRadius: BorderRadius.circular(AppRadius.pill),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(kind.icon, size: dense ? 14 : 16, color: colors.foreground),
            const SizedBox(width: AppSpacing.xxs),
            Flexible(
              child: Text(
                label ?? kind.label,
                style: (dense ? text.labelSmall : text.labelMedium)?.copyWith(
                  color: colors.foreground,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
