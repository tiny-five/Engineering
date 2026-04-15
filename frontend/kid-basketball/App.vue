<script>
import { getTraceId } from '@/stores/app'

export default {
  onLaunch() {
    getTraceId()
  }
}
</script>

<style lang="scss">
@use './src/styles/index.scss' as *;

page {
  background: var(--kb-color-page-bg);
  color: var(--kb-color-text);
  font-family: sans-serif;
}
</style>
