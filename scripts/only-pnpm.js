// pnpm 以外（npm・yarn）でのスクリプト実行を止める
// npm でのインストールは、.npmrc の engine-strict と package.json の engines.npm で止めている
const userAgent = process.env.npm_config_user_agent ?? '';
if (!userAgent.startsWith('pnpm/')) {
  console.error('\nこのプロジェクトは pnpm を使います。npm ではなく pnpm で実行してください（例: pnpm install / pnpm start）。\n');
  process.exit(1);
}
