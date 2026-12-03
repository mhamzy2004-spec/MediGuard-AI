import 'package:material_ui/material_ui.dart';

/// "Don't have an account? Sign up" row under the auth forms.
class AuthSwitchLink extends StatelessWidget {
  const AuthSwitchLink({
    super.key,
    required this.question,
    required this.action,
    required this.onPressed,
  });

  final String question;
  final String action;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    return Wrap(
      alignment: WrapAlignment.center,
      crossAxisAlignment: WrapCrossAlignment.center,
      children: [
        Text(question, style: Theme.of(context).textTheme.bodyLarge),
        TextButton(onPressed: onPressed, child: Text(action)),
      ],
    );
  }
}
