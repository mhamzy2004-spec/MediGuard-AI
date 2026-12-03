import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import 'app/app.dart';

void main() {
  // No automatic retries: failures show an error view with a "Try again"
  // button, so the user stays in control.
  runApp(ProviderScope(retry: (_, _) => null, child: const MediGuardApp()));
}
