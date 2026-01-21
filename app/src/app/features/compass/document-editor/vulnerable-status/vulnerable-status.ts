import { Component } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';

@Component({
  selector: 'app-vulnerable-status',
  imports: [
		SharedModule,
	],
  templateUrl: './vulnerable-status.html',
  styleUrl: './vulnerable-status.scss',
})
export class VulnerableStatus {

}
