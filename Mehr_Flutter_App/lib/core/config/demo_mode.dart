import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'env.dart';

/// Whether repositories use demo data instead of the API (D-023). Features
/// with no backend yet ignore this and always use demo data.
final demoModeProvider = Provider<bool>((ref) => Env.useDemoData);
