import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../features/auth/data/user.dart';
import '../../features/auth/presentation/providers/session_provider.dart';
import '../../features/notifications/presentation/providers/notifications_provider.dart';
import '../routing/routes.dart';
import '../routing/tab_navigation.dart';
import '../theme/app_icons.dart';

/// The trailing header action on every patient tab (D-036, D-040): the bell
/// with an unread badge, which opens Notifications inside the current tab.
/// Profile is a tab of its own, so there is no avatar here.
class TopBarActions extends ConsumerWidget {
  const TopBarActions({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final unread = ref.watch(unreadCountProvider);
    final user = ref.watch(sessionProvider).value;

    // Caregivers get alerts in their own tab (batch E), not the bell.
    if (user?.role == UserRole.caregiver) return const SizedBox.shrink();

    return IconButton(
      tooltip: unread == 0 ? 'Notifications' : 'Notifications, $unread unread',
      onPressed: () => context.pushInTab(Routes.notifications),
      icon: Badge(
        isLabelVisible: unread > 0,
        label: Text('$unread'),
        child: const Icon(AppIcons.alertsOutlined),
      ),
    );
  }
}
