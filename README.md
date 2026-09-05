# Drive Album Sync (MAKIDrivePhotoAlbum v1.0.1)

公開Google Driveフォルダの写真を10分ごとに取得し、2048px以下へ最適化してGitHub Pagesへ配信します。

## 初回設定

1. このフォルダの内容をGitHubのPublicリポジトリへ登録します。
2. リポジトリの Settings → Pages → Source を「GitHub Actions」にします。
3. Actions → Sync Google Drive album → Run workflow を実行します。
4. `https://GitHubユーザー名.github.io/リポジトリ名/album.json` をUnity PrefabのManifest Urlへ設定します。

`config.json` には指定済みのDrive共有URLが入っています。Driveフォルダは「リンクを知っている全員が閲覧可」にしてください。

写真の追加・削除は最大約10分でPagesへ反映され、VRChat側はPrefabの `Manifest Refresh Seconds` 間隔で再読込します。Worldの再アップロードは不要です。

Google Driveの取得は1回30秒でタイムアウトし、最大3回まで自動再試行します。それでも一時的に取得できない場合は、直前に成功した公開データを維持します。

## 定期ワークフロー停止対策

`.github/workflows/keepalive.yml` が月1回だけ活動記録を更新します。GitHubの公開リポジトリで60日間活動がない場合にスケジュール実行が停止されることを防ぐためのものです。初回設定後の追加操作は不要です。

## 今すぐ同期

`SyncDriveAlbumNow.cmd` をダブルクリックすると、定期実行を待たずに同期を開始します。
約30〜60秒後、VRChat内アルバムの更新アイコンを押してください。
