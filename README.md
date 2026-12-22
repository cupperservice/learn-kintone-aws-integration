# kintone と AWS で学ぶ業務アプリ開発演習

kintone の基本機能から、JavaScript カスタマイズ・REST API・Webhook、AWS（Lambda・API Gateway・EventBridge）との連携、チームでのハッカソンまでを学ぶ授業用の教材です。テーマごとのページで構成しているので、授業の回数や範囲に合わせて、使うページと順番を教員が決められます。

| 編 | ページ数 | 内容 |
|---|---|---|
| 1. 基本機能編 | 14 | 部活動の備品貸出管理アプリをクラス全体で作りながら、kintone の標準機能を一通り学ぶ |
| 2. JavaScript カスタマイズ編 | 3 | JavaScript で kintone の画面をカスタマイズする（JavaScript の基礎は前提知識） |
| 3. REST API・AWS連携編 | 7 | REST API・Webhook を学び、AWS と連携させる |
| 4. ハッカソン・課題解決編 | 6 | 3人1組のチームで、自分たちの困りごとを解決するアプリを企画・開発・発表する |

## 使い方

- **学生**：公開サイトを読んで授業を進めます。
- **教員**：[教員向け導入ガイド](docs/teacher-guide.md)を読んでください。授業の組み方（ページの依存関係と割り振りの例）、必要な環境、学期前の準備、自校用のサイトを公開する方法をまとめています。各ページの教員向けメモ（`docs/**/teacher-notes.md`）は公開サイトには含まれないので、このリポジトリで読みます。

学校ごとに変える値（課題提出アプリの URL、kintone のサブドメイン、Slack ワークスペースなど）は、[site.config.js](site.config.js) にまとめてあります。

## 開発

パッケージマネージャーは pnpm を使います。

```bash
pnpm install   # 依存関係のインストール
pnpm start     # 開発サーバー起動（教員向けメモも表示される）
pnpm build     # 本番用ビルド（出力: build/。教員向けメモは含まれない）
pnpm serve     # ビルド結果をローカルで確認
```

main ブランチに push すると、GitHub Actions（`.github/workflows/deploy.yml`）でビルドされ、GitHub Pages に公開されます。

## ライセンス

- 教材の文章・図・データ：[クリエイティブ・コモンズ 表示 4.0 国際（CC BY 4.0）](https://creativecommons.org/licenses/by/4.0/deed.ja)
- サンプルコード・スクリプト・サイトのソースコード：[MIT License](LICENSE)

クレジットを表示すれば、改変・再配布・自分の授業での利用は自由です。
