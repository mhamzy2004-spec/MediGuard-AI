import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/utils/validators.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/notice_banner.dart';
import '../../../../core/widgets/fields/app_text_field.dart';
import '../../../../core/widgets/fields/password_field.dart';
import '../../data/user.dart';
import '../providers/session_provider.dart';
import '../widgets/auth_layout.dart';
import '../widgets/auth_switch_link.dart';
import '../widgets/role_picker.dart';

/// S5 Signup (doc/UI_DESIGN_SPEC.md §5).
/// After successful registration, the user is redirected
/// to the login screen for authentication.
class SignupScreen extends ConsumerStatefulWidget {
  const SignupScreen({super.key, this.initialRole = UserRole.patient});

  final UserRole initialRole;

  @override
  ConsumerState<SignupScreen> createState() => _SignupScreenState();
}

class _SignupScreenState extends ConsumerState<SignupScreen> {
  final _form = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _email = TextEditingController();
  final _password = TextEditingController();
  final _confirm = TextEditingController();

  late UserRole _role = widget.initialRole;

  bool _submitting = false;
  String? _error;

  @override
  void dispose() {
    for (final c in [_name, _email, _password, _confirm]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _submit() async {
    if (_submitting || !_form.currentState!.validate()) return;

    setState(() {
      _submitting = true;
      _error = null;
    });

    try {
      await ref
          .read(sessionProvider.notifier)
          .register(
            fullName: _name.text,
            email: _email.text,
            password: _password.text,
            role: _role,
          );

      if (!mounted) return;

      // Display successful registration message.
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        const SnackBar(
          content: Text('Account created successfully. Please log in.'),
          backgroundColor: Colors.green,
          duration: Duration(seconds: 4),
        ),
      );

      // Redirect to login instead of automatic login.
      context.go(Routes.login);
    } on ApiException catch (e) {
      final message = e.kind == ApiErrorKind.conflict
          ? 'An account with this email already exists. Log in instead.'
          : e.message;

      if (mounted) {
        setState(() => _error = message);
      }
    } finally {
      if (mounted) {
        setState(() => _submitting = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    const gap = SizedBox(height: AppSpacing.md);

    return AuthLayout(
      title: 'Create account',
      subtitle: 'It takes a minute. You can add your prescription next.',
      children: [
        RolePicker(value: _role, onChanged: (r) => setState(() => _role = r)),

        const SizedBox(height: AppSpacing.lg),

        Form(
          key: _form,
          child: AutofillGroup(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                AppTextField(
                  label: 'Full name',
                  controller: _name,
                  validator: Validators.fullName,
                  textInputAction: TextInputAction.next,
                  autofillHints: const [AutofillHints.name],
                ),

                gap,

                AppTextField(
                  label: 'Email',
                  controller: _email,
                  validator: Validators.email,
                  keyboardType: TextInputType.emailAddress,
                  textInputAction: TextInputAction.next,
                  autofillHints: const [AutofillHints.email],
                ),

                gap,

                PasswordField(
                  label: 'Password',
                  controller: _password,
                  validator: Validators.newPassword,
                  textInputAction: TextInputAction.next,
                  autofillHints: const [AutofillHints.newPassword],
                ),

                gap,

                PasswordField(
                  label: 'Confirm password',
                  controller: _confirm,
                  validator: (v) =>
                      v == _password.text ? null : "Passwords don't match",
                  textInputAction: TextInputAction.done,
                  autofillHints: const [AutofillHints.newPassword],
                  onFieldSubmitted: (_) => _submit(),
                ),
              ],
            ),
          ),
        ),

        if (_error != null) ...[
          gap,
          NoticeBanner(message: _error!, tone: NoticeTone.error),
        ],

        const SizedBox(height: AppSpacing.xl),

        AppButton(
          label: 'Create account',
          isLoading: _submitting,
          onPressed: _submit,
        ),

        gap,

        AuthSwitchLink(
          question: 'Already have an account?',
          action: 'Log in',
          onPressed: () => context.go(Routes.login),
        ),
      ],
    );
  }
}
