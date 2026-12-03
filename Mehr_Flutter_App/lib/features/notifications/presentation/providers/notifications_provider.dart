import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/utils/clock.dart';
import '../../data/app_notification.dart';
import '../../data/demo_notifications.dart';

/// The inbox, newest first, with read state kept on this device (demo only:
/// the backend has no notifications API).
class NotificationsNotifier extends Notifier<List<AppNotification>> {
  @override
  List<AppNotification> build() =>
      demoNotifications(ref.watch(clockProvider)())
        ..sort((a, b) => b.createdAt.compareTo(a.createdAt));

  void markRead(String id) =>
      state = [for (final n in state) n.id == id ? n.read() : n];

  void markAllRead() => state = [for (final n in state) n.read()];
}

final notificationsProvider =
    NotifierProvider<NotificationsNotifier, List<AppNotification>>(
      NotificationsNotifier.new,
    );

final unreadCountProvider = Provider<int>(
  (ref) => ref.watch(notificationsProvider).where((n) => !n.isRead).length,
);
