import { Component, Input } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';

@Component({
  selector: 'app-wealth-journey',
  imports: [
		SharedModule,
	],
  templateUrl: './wealth-journey.html',
  styleUrl: './wealth-journey.scss',
})
export class WealthJourney {
	@Input() collapsed: boolean = true;
}
