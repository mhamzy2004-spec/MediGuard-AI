import 'package:flutter/foundation.dart';

import '../../auth/data/user.dart';

@immutable
class Profile {
  const Profile({
    required this.id,
    required this.fullName,
    required this.email,
    required this.role,
    required this.isActive,
    this.patientId,
    this.caregiverId,
    this.phoneNumber,
    this.dateOfBirth,
    this.gender,
  });

  final int id;
  final String fullName;
  final String email;
  final UserRole role;
  final bool isActive;

  final int? patientId;
  final int? caregiverId;

  final String? phoneNumber;
  final DateTime? dateOfBirth;
  final String? gender;

  factory Profile.fromJson(Map<String, dynamic> json) {
    return Profile(
      id: json['id'] as int,
      fullName: json['full_name'] as String,
      email: json['email'] as String,
      role: UserRole.fromJson(json['role'] as String),
      isActive: json['is_active'] as bool,
      patientId: json['patient_id'] as int?,
      caregiverId: json['caregiver_id'] as int?,
      phoneNumber: json['phone_number'] as String?,
      dateOfBirth: json['date_of_birth'] == null
          ? null
          : DateTime.parse(json['date_of_birth'] as String),
      gender: json['gender'] as String?,
    );
  }

  bool get isPatient => role == UserRole.patient;

  bool get isCaregiver => role == UserRole.caregiver;

  bool get isComplete {
    final hasPhone = phoneNumber != null && phoneNumber!.trim().isNotEmpty;

    if (isPatient) {
      return hasPhone &&
          dateOfBirth != null &&
          gender != null &&
          gender!.trim().isNotEmpty;
    }

    if (isCaregiver) {
      return hasPhone;
    }

    return false;
  }

  String get initials {
    final result = fullName
        .trim()
        .split(RegExp(r'\s+'))
        .where((word) => word.isNotEmpty)
        .take(2)
        .map((word) => word[0])
        .join()
        .toUpperCase();

    return result.isEmpty ? 'U' : result;
  }
}
