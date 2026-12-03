/// Form validators. Limits mirror the backend schemas (app/schemas/auth.py)
/// so users see the problem before the server does.
abstract final class Validators {
  static final _email = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

  static String? required(String? value, String message) =>
      (value ?? '').trim().isEmpty ? message : null;

  static String? email(String? value) {
    final text = (value ?? '').trim();
    if (text.isEmpty) return 'Enter your email address';
    if (!_email.hasMatch(text)) {
      return 'Enter an email address like name@example.com';
    }
    return null;
  }

  static String? fullName(String? value) {
    final text = (value ?? '').trim();
    if (text.isEmpty) return 'Enter your full name';
    if (text.length < 2) return 'Name must be at least 2 characters';
    if (text.length > 150) return 'Name must be 150 characters or fewer';
    return null;
  }

  static String? newPassword(String? value) {
    final text = value ?? '';
    if (text.isEmpty) return 'Create a password';
    if (text.length < 8) return 'Use at least 8 characters';
    if (text.length > 128) return 'Use 128 characters or fewer';
    return null;
  }

  static String? loginPassword(String? value) =>
      (value ?? '').isEmpty ? 'Enter your password' : null;
}
