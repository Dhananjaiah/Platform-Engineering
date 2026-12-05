import { createBackendModule } from '@backstage/backend-plugin-api';
import {
  createTemplateAction,
  scaffolderActionsExtensionPoint,
} from '@backstage/plugin-scaffolder-node';
import fs from 'node:fs';
import path from 'node:path';

// Stand-in for "publish to a Git repository": copy the finished files into a folder.
const publishFolder = createTemplateAction({
  id: 'fastbite:publish:folder',
  description: 'Copies the generated files to the folder named in FASTBITE_REPOS_DIR.',
  schema: {
    input: { name: z => z.string().describe('Folder name for the new repository') },
    output: { path: z => z.string().describe('Where the files were written') },
  },
  async handler(ctx) {
    const root = process.env.FASTBITE_REPOS_DIR;
    if (!root) throw new Error('FASTBITE_REPOS_DIR is not set');
    const target = path.join(root, ctx.input.name);
    if (fs.existsSync(target)) throw new Error(`${target} already exists; refusing to overwrite`);
    fs.cpSync(ctx.workspacePath, target, { recursive: true });
    ctx.logger.info(`Published ${ctx.input.name} to ${target}`);
    ctx.output('path', target);
  },
});

export default createBackendModule({
  pluginId: 'scaffolder',
  moduleId: 'fastbite',
  register(env) {
    env.registerInit({
      deps: { scaffolder: scaffolderActionsExtensionPoint },
      async init({ scaffolder }) {
        scaffolder.addActions(publishFolder);
      },
    });
  },
});
