import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/widgets/feedback/state_views.dart';
import '../../features/auth/presentation/providers/session_provider.dart';

/// Shown while the saved session is restored. If restoring fails (e.g. no
/// connection), explains why and offers a retry. The branded splash (S1)
/// replaces this in batch C.
class StartingScreen extends ConsumerWidget {
  const StartingScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final session = ref.watch(sessionProvider);
    return Scaffold(
      body: SafeArea(
        child: session.hasError
            ? ErrorView(
                title: "We couldn't check your account",
                message: "Can't reach the server. Check your connection and try again.",
                onRetry: () => ref.invalidate(sessionProvider),
              )
            : const LoadingView(label: 'Opening MediGuard AI'),
      ),
    );
  }
}
