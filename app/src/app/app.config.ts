
import { ApplicationConfig, provideZoneChangeDetection, provideZonelessChangeDetection } from '@angular/core';

import { provideRouter } from '@angular/router';
import { routes } from './app.routes';

import { Store } from '@services/store/store.service';

import { ConfirmationService, MessageService } from 'primeng/api';
import { providePrimeNG } from 'primeng/config';
import Aura from '@primeuix/themes/aura';
import { EvexiaTheme } from './app.theme';

export const appConfig: ApplicationConfig = {
	providers: [
		provideZonelessChangeDetection(),
		Store,
		MessageService,
		ConfirmationService,
		provideRouter(routes),
		providePrimeNG({ theme: { preset: EvexiaTheme } }),
	]
};
