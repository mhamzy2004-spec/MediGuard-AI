import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/fields/app_text_field.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../providers/profile_provider.dart';

class ChangePasswordScreen extends ConsumerStatefulWidget {
  const ChangePasswordScreen({super.key});

  @override
  ConsumerState<ChangePasswordScreen> createState() =>
      _ChangePasswordScreenState();
}

class _ChangePasswordScreenState extends ConsumerState<ChangePasswordScreen> {
  final _formKey = GlobalKey<FormState>();

  final _currentPasswordController = TextEditingController();
  final _newPasswordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();

  bool _hideCurrentPassword = true;
  bool _hideNewPassword = true;
  bool _hideConfirmPassword = true;

  bool _isSaving = false;

  @override
  void dispose() {
    _currentPasswordController.dispose();
    _newPasswordController.dispose();
    _confirmPasswordController.dispose();

    super.dispose();
  }

  String? _validateCurrentPassword(String? value) {
    if (value == null || value.isEmpty) {
      return 'Please enter your current password.';
    }

    if (value.length > 128) {
      return 'Password must not exceed 128 characters.';
    }

    return null;
  }

  String? _validateNewPassword(String? value) {
    if (value == null || value.isEmpty) {
      return 'Please enter a new password.';
    }

    if (value.length < 8) {
      return 'Password must contain at least 8 characters.';
    }

    if (value.length > 128) {
      return 'Password must not exceed 128 characters.';
    }

    if (value == _currentPasswordController.text) {
      return 'New password must be different.';
    }

    return null;
  }

  String? _validateConfirmPassword(String? value) {
    if (value == null || value.isEmpty) {
      return 'Please confirm your new password.';
    }

    if (value != _newPasswordController.text) {
      return 'Passwords do not match.';
    }

    return null;
  }

  Future<void> _changePassword() async {
    if (_isSaving) return;

    if (!_formKey.currentState!.validate()) {
      return;
    }

    setState(() {
      _isSaving = true;
    });

    try {
      await ref
          .read(profileProvider.notifier)
          .changePassword(
            currentPassword: _currentPasswordController.text,
            newPassword: _newPasswordController.text,
          );

      if (!mounted) return;

      _currentPasswordController.clear();
      _newPasswordController.clear();
      _confirmPasswordController.clear();

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Password changed successfully.'),
          backgroundColor: Colors.green,
        ),
      );

      Navigator.of(context).pop(true);
    } on ApiException catch (error) {
      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(error.message)));
    } catch (_) {
      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Unable to change password. Please try again.'),
        ),
      );
    } finally {
      if (mounted) {
        setState(() {
          _isSaving = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;

    return AppScaffold(
      title: 'Change Password',
      maxWidth: AppSizes.maxFormWidth,
      body: Form(
        key: _formKey,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            AppCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Icon(Icons.lock_outline, size: 48, color: scheme.primary),

                  const SizedBox(height: AppSpacing.md),

                  Text(
                    'Secure your account',
                    style: text.titleLarge,
                    textAlign: TextAlign.center,
                  ),

                  const SizedBox(height: AppSpacing.sm),

                  const Text(
                    'Choose a strong password to protect '
                    'your MediGuard AI account.',
                    textAlign: TextAlign.center,
                  ),

                  const SizedBox(height: AppSpacing.xl),

                  // Current password
                  AppTextField(
                    label: 'Current password',
                    controller: _currentPasswordController,
                    obscureText: _hideCurrentPassword,
                    validator: _validateCurrentPassword,
                    enabled: !_isSaving,
                    suffix: IconButton(
                      tooltip: _hideCurrentPassword
                          ? 'Show current password'
                          : 'Hide current password',
                      icon: Icon(
                        _hideCurrentPassword
                            ? Icons.visibility_outlined
                            : Icons.visibility_off_outlined,
                      ),
                      onPressed: () {
                        setState(() {
                          _hideCurrentPassword = !_hideCurrentPassword;
                        });
                      },
                    ),
                  ),

                  const SizedBox(height: AppSpacing.md),

                  // New password
                  AppTextField(
                    label: 'New password',
                    controller: _newPasswordController,
                    obscureText: _hideNewPassword,
                    validator: _validateNewPassword,
                    enabled: !_isSaving,
                    suffix: IconButton(
                      tooltip: _hideNewPassword
                          ? 'Show new password'
                          : 'Hide new password',
                      icon: Icon(
                        _hideNewPassword
                            ? Icons.visibility_outlined
                            : Icons.visibility_off_outlined,
                      ),
                      onPressed: () {
                        setState(() {
                          _hideNewPassword = !_hideNewPassword;
                        });
                      },
                    ),
                  ),

                  const SizedBox(height: AppSpacing.md),

                  // Confirm password
                  AppTextField(
                    label: 'Confirm new password',
                    controller: _confirmPasswordController,
                    obscureText: _hideConfirmPassword,
                    validator: _validateConfirmPassword,
                    enabled: !_isSaving,
                    suffix: IconButton(
                      tooltip: _hideConfirmPassword
                          ? 'Show confirmation password'
                          : 'Hide confirmation password',
                      icon: Icon(
                        _hideConfirmPassword
                            ? Icons.visibility_outlined
                            : Icons.visibility_off_outlined,
                      ),
                      onPressed: () {
                        setState(() {
                          _hideConfirmPassword = !_hideConfirmPassword;
                        });
                      },
                    ),
                  ),

                  const SizedBox(height: AppSpacing.md),

                  Text('Password requirements', style: text.titleSmall),

                  const SizedBox(height: AppSpacing.xs),

                  const Text(
                    '• At least 8 characters\n'
                    '• Maximum 128 characters\n'
                    '• Different from your current password\n'
                    '• New and confirm passwords must match',
                  ),
                ],
              ),
            ),

            const SizedBox(height: AppSpacing.xl),

            AppButton(
              label: 'Change Password',
              icon: Icons.lock_outline,
              isLoading: _isSaving,
              onPressed: _isSaving ? null : _changePassword,
            ),

            const SizedBox(height: AppSpacing.sm),

            AppButton(
              label: 'Cancel',
              variant: AppButtonVariant.secondary,
              onPressed: _isSaving ? null : () => Navigator.of(context).pop(),
            ),
          ],
        ),
      ),
    );
  }
}
