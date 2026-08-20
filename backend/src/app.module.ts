import { Module } from '@nestjs/common';
import { FacturasModule } from './facturas/facturas.module';
import { PrismaModule } from './prisma/prisma.module';

@Module({
  imports: [PrismaModule, FacturasModule],
})
export class AppModule {}
