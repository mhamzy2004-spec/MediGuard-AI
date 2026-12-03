import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/routing/tab_navigation.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/feedback/state_views.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../providers/notifications_provider.dart';
import '../widgets/notification_tile.dart';

/// S8 Notifications (doc/UI_DESIGN_SPEC.md §11), opened from the bell in
/// any tab. Tapping a dose reminder marks it read and opens that dose.
class NotificationsScreen extends ConsumerWidget {
  const NotificationsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final items = ref.watch(notificationsProvider);
    final unread = ref.watch(unreadCountProvider);
    final notifier = ref.read(notificationsProvider.notifier);

    return AppScaffold(
      title: 'Notifications',
      subtitle: unread == 0 ? 'All caught up' : '$unread unread',
      demoReason:
          'Notifications will come from the server once it supports them.',
      onClose: () => context.go(Routes.home),
      actions: [
        if (unread > 0)
          IconButton(
            tooltip: 'Mark all as read',
            onPressed: notifier.markAllRead,
            icon: const Icon(AppIcons.markAllRead),
          ),
      ],
      maxWidth: AppSizes.maxFormWidth + 160,
      body: items.isEmpty
          ? const SizedBox(
              height: 360,
              child: EmptyState(
                icon: AppIcons.alertsOutlined,
                title: 'No notifications',
                message:
                    'Dose reminders and updates about your prescriptions '
                    'will appear here.',
              ),
            )
          : Card(
              clipBehavior: Clip.antiAlias,
              child: Column(
                children: [
                  for (final (i, n) in items.indexed) ...[
                    if (i > 0) const Divider(indent: 64),
                    NotificationTile(
                      notification: n,
                      onTap: () {
                        notifier.markRead(n.id);
                        if (n.doseId != null) {
                          context.pushInTab(Routes.dose(n.doseId!));
                        }
                      },
                    ),
                  ],
                ],
              ),
            ),
    );
  }
}
