import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/config/demo_mode.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/utils/validators.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/notice_banner.dart';
import '../../../../core/widgets/fields/app_text_field.dart';
import '../../../../core/widgets/fields/password_field.dart';
import '../providers/session_provider.dart';
import '../widgets/auth_layout.dart';
import '../widgets/auth_switch_link.dart';

/// S4 Login (doc/UI_DESIGN_SPEC.md §4). On success the router sends the
/// user to their role's home.
class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _form = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _password = TextEditingController();
  bool _submitting = false;
  String? _error;

  @override
  void dispose() {
    _email.dispose();
    _password.dispose();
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
          .login(_email.text, _password.text);
    } on ApiException catch (e) {
      final message = e.kind == ApiErrorKind.unauthorized
          ? 'That email and password don\'t match. Check them and try again.'
          : e.message;
      if (mounted) setState(() => _error = message);
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    const gap = SizedBox(height: AppSpacing.md);
    return AuthLayout(
      title: 'Welcome back',
      subtitle: "Log in to see today's medicines.",
      children: [
        if (ref.watch(demoModeProvider)) ...[
          const NoticeBanner(
            tone: NoticeTone.demo,
            message: 'Demo mode: any email and password signs you in.',
          ),
          gap,
        ],
        Form(
          key: _form,
          child: AutofillGroup(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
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
                  validator: Validators.loginPassword,
                  textInputAction: TextInputAction.done,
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
        AppButton(label: 'Log in', isLoading: _submitting, onPressed: _submit),
        gap,
        AuthSwitchLink(
          question: "Don't have an account?",
          action: 'Sign up',
          onPressed: () => context.go(Routes.signup),
        ),
      ],
    );
  }
}
