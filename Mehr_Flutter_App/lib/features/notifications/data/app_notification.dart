import 'package:flutter/foundation.dart';

/// Categories from doc/UI_DESIGN_SPEC.md §11.
enum NotificationCategory {
  doseReminder('Dose reminder'),
  missedDose('Missed dose'),
  prescriptionAdded('Prescription added'),
  caregiverAlert('Caregiver alert');

  const NotificationCategory(this.label);

  final String label;
}

@immutable
class AppNotification {
  const AppNotification({
    required this.id,
    required this.category,
    required this.title,
    required this.message,
    required this.createdAt,
    this.medicine,
    this.doseId,
    this.isRead = false,
  });

  final String id;
  final NotificationCategory category;
  final String title;
  final String message;
  final DateTime createdAt;
  final String? medicine;

  /// The dose a reminder opens, if any.
  final String? doseId;
  final bool isRead;

  AppNotification read() => AppNotification(
    id: id,
    category: category,
    title: title,
    message: message,
    createdAt: createdAt,
    medicine: medicine,
    doseId: doseId,
    isRead: true,
  );
}
