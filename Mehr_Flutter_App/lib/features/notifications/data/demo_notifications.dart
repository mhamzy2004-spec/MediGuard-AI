import '../../../core/utils/clock.dart';
import '../../schedule/data/demo_dose_repository.dart';
import 'app_notification.dart';

/// Sample inbox for a patient (D-023). There is no notifications backend
/// yet, so this is the only source. Dose ids match [DemoDoseRepository].
List<AppNotification> demoNotifications(DateTime now) {
  final today = now.dateOnly;
  final yesterday = today.subtract(const Duration(days: 1));
  DateTime at(DateTime day, int hour, [int minute = 0]) =>
      DateTime(day.year, day.month, day.day, hour, minute);

  return [
    AppNotification(
      id: 'n1',
      category: NotificationCategory.doseReminder,
      title: 'Time for your 2:00 PM dose',
      message: 'Take 1 tablet of Norvasc 5 mg.',
      medicine: 'Norvasc 5 mg',
      doseId: DemoDoseRepository.idFor(today, 'norvasc', (14, 0)),
      createdAt: at(today, 13, 30),
    ),
    AppNotification(
      id: 'n2',
      category: NotificationCategory.doseReminder,
      title: 'Time for your 9:00 AM dose',
      message: 'Take 1 tablet of Concor 5 mg.',
      medicine: 'Concor 5 mg',
      doseId: DemoDoseRepository.idFor(today, 'concor', (9, 0)),
      createdAt: at(today, 8, 30),
      isRead: true,
    ),
    AppNotification(
      id: 'n3',
      category: NotificationCategory.missedDose,
      title: 'A dose was not recorded',
      message: 'Your 10:00 PM dose of Lipitor 10 mg has no response.',
      medicine: 'Lipitor 10 mg',
      doseId: DemoDoseRepository.idFor(yesterday, 'lipitor', (22, 0)),
      createdAt: at(yesterday, 23, 5),
    ),
    AppNotification(
      id: 'n4',
      category: NotificationCategory.prescriptionAdded,
      title: 'Prescription saved',
      message: 'Your prescription with 2 medicines is waiting to be verified.',
      createdAt: at(today.subtract(const Duration(days: 3)), 17, 20),
      isRead: true,
    ),
  ];
}
