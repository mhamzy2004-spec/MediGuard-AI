import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_icons.dart';
import '../../../app/theme/app_tokens.dart';
import '../buttons/app_button.dart';
import 'state_message.dart';

/// Loading state: a spinner with a short description for screen readers.
class LoadingView extends StatelessWidget {
  const LoadingView({super.key, this.label = 'Loading'});

  final String label;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Semantics(
        label: label,
        liveRegion: true,
        child: const CircularProgressIndicator(),
      ),
    );
  }
}

/// Empty state: says what's missing and invites the next step.
class EmptyState extends StatelessWidget {
  const EmptyState({
    super.key,
    required this.title,
    required this.message,
    this.icon = AppIcons.empty,
    this.actionLabel,
    this.onAction,
  });

  final String title;
  final String message;
  final IconData icon;
  final String? actionLabel;
  final VoidCallback? onAction;

  @override
  Widget build(BuildContext context) {
    return StateMessage(
      icon: icon,
      title: title,
      message: message,
      action: actionLabel == null
          ? null
          : AppButton(label: actionLabel!, onPressed: onAction, expand: false),
    );
  }
}

/// Error state: what went wrong, how to fix it, and a retry.
class ErrorView extends StatelessWidget {
  const ErrorView({
    super.key,
    required this.message,
    this.title = 'Something went wrong',
    this.onRetry,
  });

  final String title;
  final String message;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) {
    final missed = context.tokens.missed;
    return StateMessage(
      icon: AppIcons.error,
      iconColor: missed.foreground,
      iconBackground: missed.background,
      title: title,
      message: message,
      action: onRetry == null
          ? null
          : AppButton(
              label: 'Try again',
              icon: AppIcons.retry,
              variant: AppButtonVariant.secondary,
              onPressed: onRetry,
              expand: false,
            ),
    );
  }
}
