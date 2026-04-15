<script>
import { getTraceId } from '@/stores/app'

export default {
  onLaunch() {
    // Ensure trace id is available as early as possible (also persisted in storage).
    getTraceId()
  }
}
</script>

<style lang="scss">
@use './styles/index.scss' as *;

page {
  background: var(--kb-color-page-bg);
  color: var(--kb-color-text);
  font-family: sans-serif;
}
</style>
