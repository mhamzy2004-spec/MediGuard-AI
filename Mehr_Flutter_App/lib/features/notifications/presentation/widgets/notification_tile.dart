import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/utils/clock.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/status/status_kind.dart';
import '../../data/app_notification.dart';

/// One compact inbox row. Unread rows have a bold title and a dot, and say
/// "Unread" to screen readers, so the state is never colour-only.
class NotificationTile extends ConsumerWidget {
  const NotificationTile({
    super.key,
    required this.notification,
    required this.onTap,
  });

  final AppNotification notification;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final n = notification;
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;
    final (icon, kind) = switch (n.category) {
      NotificationCategory.doseReminder => (AppIcons.due, StatusKind.due),
      NotificationCategory.missedDose => (AppIcons.missed, StatusKind.missed),
      NotificationCategory.prescriptionAdded => (
        AppIcons.prescription,
        StatusKind.upcoming,
      ),
      NotificationCategory.caregiverAlert => (
        AppIcons.caregiver,
        StatusKind.skipped,
      ),
    };
    final colors = kind.colors(context);
    final when = Formatters.relative(
      context,
      n.createdAt,
      ref.watch(clockProvider)(),
    );

    return Semantics(
      button: true,
      onTap: onTap,
      label:
          '${n.isRead ? '' : 'Unread. '}${n.category.label}. ${n.title}. '
          '${n.message} $when',
      excludeSemantics: true,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.md,
            vertical: AppSpacing.sm,
          ),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              CircleAvatar(
                radius: 18,
                backgroundColor: colors.background,
                child: Icon(icon, size: 20, color: colors.foreground),
              ),
              const SizedBox(width: AppSpacing.sm),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      n.title,
                      style: text.titleSmall?.copyWith(
                        fontWeight: n.isRead
                            ? FontWeight.w500
                            : FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(n.message, style: text.bodyMedium),
                    const SizedBox(height: AppSpacing.xxs),
                    Text('${n.category.label} · $when', style: text.bodySmall),
                  ],
                ),
              ),
              SizedBox(
                width: AppSpacing.md,
                child: n.isRead
                    ? null
                    : Align(
                        alignment: Alignment.topRight,
                        child: Padding(
                          padding: const EdgeInsets.only(top: 6),
                          child: CircleAvatar(
                            radius: 4,
                            backgroundColor: scheme.primary,
                          ),
                        ),
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
